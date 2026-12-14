from manim import *
import math
import random

amplitude = 2
length = 6
tension = 40
density = 1

membrane_width = 2 # x dir
membrane_length = 4 # y dir

time_scale = 1

animation_length = 10

class FreeMembraneVibration(ThreeDScene):
   def construct(self):
      self.set_camera_orientation(PI/4, PI/2, 0)
      
      membrane = Rectangle(height=membrane_width, width=membrane_length, fill_opacity = 1, fill_color=WHITE)

      self.add(membrane)

      self.wait(1)
      
      self.move_camera(PI/4, PI, 0)

   def membrane_vibration(self, x, y, t):
      shape = math.sin(PI * x / membrane_width) * math.sin(PI * y / membrane_length)

      time_amplitude = math.cos(self.frequency(1, 1) * t)

      displacement = shape * time_amplitude

      return displacement

   def frequency(self, m, n):
      return (tension / density) * PI * math.sqrt(m**0.5 / membrane_width**0.5 + n**0.5 / membrane_length**0.5)