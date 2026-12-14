from manim import *
import math
import random

amplitude = 0.5
length = 6
tension = 20
density = 1

membrane_width = 2 # x dir
membrane_length = 4 # y dir

time_scale = 1

animation_length = 3

class FreeMembraneVibration(ThreeDScene):
   def construct(self):
      self.set_camera_orientation(PI/4, PI/2, 0)
      
      membrane = Surface(
            lambda u, v: np.array([
                u - membrane_width / 2,
                v - membrane_length / 2,
                0
            ]),
            u_range=[0, membrane_width],
            v_range=[0, membrane_length],
            resolution=(24, 48),  # Grid resolution (x_steps, y_steps)
            fill_opacity=0.85
      )

      self.add(membrane)
      
      self.move_camera(PI/4, PI, 0)

      self.play(Homotopy(homotopy=self.membrane_vibration, mobject=membrane), run_time=animation_length, rate_func=linear)
      
      self.move_camera(PI/2, PI, 0)
      self.move_camera(PI, PI, 0)
      self.move_camera(PI, 0, 0)
      self.move_camera(PI/2, PI/2, 0)

   def membrane_vibration(self, x, y, z, t):
      u = x + membrane_width / 2
      v = y + membrane_length / 2

      mode_shape = math.sin(PI * u / membrane_width) * math.sin(PI * v / membrane_length)

      time_amplitude = math.cos(self.frequency(1, 1) * t * time_scale)

      displacement = amplitude * mode_shape * time_amplitude

      new_point = (x, y, z + displacement)

      return new_point

   def frequency(self, m, n):
      return (tension / density) * PI * math.sqrt((m / membrane_width)**2 + (n / membrane_length)**2)