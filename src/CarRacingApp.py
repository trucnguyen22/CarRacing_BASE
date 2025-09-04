import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import cv2
import numpy as np
from lib.SimulatorClient import SimulatorClient
from components.image_processing import get_road_center, get_road_mask
from components.pid_controller import PID


class CarRacingApp:
    dt = 1
    
    def __init__(self) -> None:
        self.client = SimulatorClient()
        self.pid = PID(Kp=0.1, Kd=0.02)
        self.running = False
        self.list_of_errors = []
        
    def process_frame(self, frame, seg):
        # seg.shape = (180, 320, 3)
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cv2.imshow("Lane Detection", gray)
        # cv2.imshow("Lane seg", seg)
        
        road_mask = get_road_mask(seg)
        road_center = get_road_center(road_mask)
        set_point = int(seg.shape[1] / 2) - 40
        
        error = road_center - set_point
        pid_output = self.pid.update(error, CarRacingApp.dt)
        self.list_of_errors.append(error)
        print(f"pid_output: {pid_output}")
        
        angle = pid_output * 2
        angle = np.clip(angle, -25, 25)

        speed = (1 / (float(abs(pid_output * 2)) + 1.001)) * 30
        speed = np.clip(speed, -100, 100)
        
        print(f"angle: {angle}")
        print(f"speed: {speed}")
        print("-----")
        self.client.send_control(angle, speed)

    def run(self) -> None:
        self.running = True
        try:
            while self.running:
                self.client.update(get_raw=True, get_seg=True)
                frame = self.client.raw_image
                seg = self.client.seg_image
                
                if frame is not None and seg is not None:
                    self.process_frame(frame, seg)

                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break

        finally:
            self.shutdown()
            # for idx, error in enumerate(self.list_of_errors):
            #     with open("errors_withD.txt", "a") as f:
            #         f.write(f"{idx} {error}")
            #         f.write("\n")
            cv2.destroyAllWindows()

    def shutdown(self) -> None:
        if self.client:
            print("[INFO] Shutting down CarRacingApp...")
            self.client.close()
        self.running = False

    def __del__(self):
        self.shutdown()