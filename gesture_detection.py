"""
Gesture detection module.
Detects gestures based on hand landmarks.
"""
import numpy as np

class GestureDetector:
    def __init__(self, confidence_threshold=0.7):
        self.confidence_threshold = confidence_threshold

    def fingers_up(self, lm_list):
        # Returns a list of 5 ints: 1 if finger is up, 0 if down
        if not lm_list or len(lm_list) < 21:
            return [0, 0, 0, 0, 0]
        tips = [4, 8, 12, 16, 20]
        fingers = []
        
        # Determine if hand is right or left (based on x coordinates)
        # For right hand, index MCP (5) is physically left of pinky MCP (17) on a mirrored screen
        is_right_hand = lm_list[5][1] < lm_list[17][1]
        
        # Thumb: tip x further from the center than the IP joint (index 3)
        if is_right_hand:
            fingers.append(1 if lm_list[tips[0]][1] < lm_list[tips[0] - 1][1] else 0)
        else:
            fingers.append(1 if lm_list[tips[0]][1] > lm_list[tips[0] - 1][1] else 0)
            
        # Index, Middle, Ring, Pinky: tip y < pip y (up)
        for i, tip in enumerate(tips[1:], start=1):
            fingers.append(1 if lm_list[tip][2] < lm_list[tip - 2][2] else 0)
            
        return fingers

    def detect_gesture(self, lm_list, prev_lm_list=None):
        # Returns gesture name string
        fingers = self.fingers_up(lm_list)
        
        # Fist: index, middle, ring, pinky down (ignore thumb state)
        if fingers[1:] == [0, 0, 0, 0]:
            return "Fist"  # Pause
            
        # Two fingers up: index and middle up, ring and pinky down (ignore thumb)
        if fingers[1:] == [1, 1, 0, 0]:
            return "Two Fingers Up"  # Fast Forward
            
        # Two fingers down: index and middle down, ring and pinky up (ignore thumb)
        if fingers[1:] == [0, 0, 1, 1]:
            return "Two Fingers Down"  # Rewind
            
        # Open hand: sum of all fingers >= 4
        if sum(fingers) >= 4:
            return "Open Hand"  # Play/Resume
            
        return "Unknown"