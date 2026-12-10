"""Shared local rate budget and fail-closed circuit breaker for NCBI clients."""
from contextlib import contextmanager
from pathlib import Path
import json
import os
import threading
import time

_THREAD_LOCK = threading.RLock()
DEFAULT_STATE = Path(__file__).resolve().parents[1] / '.cache/ncbi-policy'


class PolicyStop(RuntimeError):
    pass


class SharedPolicy:
    def __init__(self, directory=DEFAULT_STATE, rate=2):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        if not 0 < rate <= 2:
            raise ValueError('Project rate must be >0 and <=2 requests/second')
        self.interval = 1/rate + .05

    @contextmanager
    def state(self):
        # OS releases locks on process exit; never delete someone else's lock.
        with _THREAD_LOCK, (self.directory/'lock').open('a+b') as lock:
            lock.seek(0,2)
            if lock.tell()==0:
                lock.write(b'0')
                lock.flush()
            lock.seek(0)
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(lock.fileno(),msvcrt.LK_LOCK,1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
            try:
                path=self.directory/'state.json'
                data=json.loads(path.read_text()) if path.exists() else {}
                yield data
                temp=self.directory/'state.tmp'
                temp.write_text(json.dumps(data))
                temp.replace(path)
            finally:
                lock.seek(0)
                if os.name=='nt':
                    msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
                else:
                    fcntl.flock(lock.fileno(),fcntl.LOCK_UN)

    def acquire(self):
        with self.state() as state:
            if state.get('stopped'):
                raise PolicyStop('NCBI circuit stopped; report to researcher before resuming')
            time.sleep(max(0,state.get('next_at',0)-time.time()))
            state['next_at']=time.time()+self.interval

    def signal(self, code):
        with self.state() as state:
            if code in (401,403):
                state['stopped']='access_denied'
            elif code==429:
                state['rate_warnings']=state.get('rate_warnings',0)+1
                if state['rate_warnings']>=2:
                    state['stopped']='repeated_rate_limit'
            stopped=bool(state.get('stopped'))
        if stopped:
            raise PolicyStop('NCBI access/rate warning: stopped; notify researcher')
