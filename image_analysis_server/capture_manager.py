import time

class CaptureManager:
    def __init__(self):
        self.last_good_time = None

    def check(self, ok):
        now = time.time()

        if ok:
            if self.last_good_time is None:
                self.last_good_time = now
            elif now - self.last_good_time > 1.0:
                return True   # 1 saniye sabit → foto çek
        else:
            self.last_good_time = None

        return False
