class PID:
    def __init__(self, Kp, Kd):
        self.Kp = Kp
        self.Kd = Kd
        self.prev_error = 0
        
    def update(self, error, dt):
        grad = (error - self.prev_error) / dt if dt > 0 else 0
        output = self.Kp * error + self.Kd * grad
        self.prev_error = error
        return output