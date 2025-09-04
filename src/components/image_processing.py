import numpy as np

def get_road_mask(image):
    is_black = np.all(image == [0, 0, 0], axis=2)
    road_mask = ~is_black
    return road_mask.astype(np.uint8)

def get_road_center(road_mask, row=140):
    indices = np.where(road_mask[row] == 1)[0]
    if len(indices) == 0:
        return None
    return int(np.mean(indices))