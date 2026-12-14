from manim import *
import math
import random

amplitude = 2
length = 6
stress = 40
rho = 1

sound_velocity = 3
sound_frequency = 1.5
sound_amplitude = 0.4


membrane_top_y = 3
membrane_bottom_y = membrane_top_y - length
membrane_x = 2
speaker_x = math.ceil(-config.frame_width / 2 + 0.5) - sound_amplitude

dot_radius = 0.05
buff_fix = -2 * dot_radius

particle_density = 3

time_scale = 1

animation_length = 10

class ForcedStringVibration(Scene):
    def construct(self):
        print(f"x_range: [{speaker_x}, {membrane_x}]")
        print(f"y_range: [{membrane_bottom_y}, {membrane_top_y}]")

        rows, cols = math.ceil((membrane_top_y - membrane_bottom_y) * particle_density), math.floor((membrane_x + sound_amplitude - speaker_x) * particle_density)
        spacing = 1 / particle_density

        print(f"rows: {rows}, cols: {cols}, spacing: {spacing}, num_dots: {rows * cols * math.ceil(spacing ** 2)}")

        dots = VGroup(*[
            Dot(radius=0.05)
            for i in range(rows * cols * math.ceil(spacing ** 2))
        ])

        print(f"buff_fix: {buff_fix}")

        dots.arrange_in_grid(rows=rows, cols=cols, buff=spacing+buff_fix)

        dots.move_to((speaker_x + sound_amplitude+buff_fix, membrane_top_y+buff_fix, 0), aligned_edge=UL)

        membrane = Line([membrane_x, membrane_top_y, 0], [membrane_x, membrane_bottom_y, 0])

        top_tube = Line([speaker_x-sound_amplitude, membrane_top_y, 0], [membrane_x, membrane_top_y, 0])
        bottom_tube = Line([speaker_x-sound_amplitude, membrane_bottom_y, 0], [membrane_x, membrane_bottom_y, 0])

        speaker = Line([speaker_x, membrane_bottom_y, 0], [speaker_x, membrane_top_y, 0])


        membrane.insert_n_curves(100)

        def particle_updater(mob):
            t = self.time_tracker.get_value()

            new_pos = self.sound_wave(*mob.initial_pos, t)

            membrane_x_at_height = self.vibration_func(membrane_x, mob.get_y(), 0, t)[0]

            mob.move_to(new_pos)
            if mob.get_x() > membrane_x_at_height:
                mob.move_to(
                    (membrane_x_at_height, 
                    mob.get_y(), 
                    mob.get_z()))
            #     mob.set_opacity(0.5)
            # else:
            #     mob.set_opacity(1)

        # Init dot variables
        for dot in dots:
            dot.initial_pos = (dot.get_x(), dot.get_y(), dot.get_z())
        speaker.initial_pos = (speaker.get_x(), speaker.get_y(), speaker.get_z())

        self.time_tracker = ValueTracker(0)
        for dot in dots:
            dot.add_updater(particle_updater)
        speaker.add_updater(particle_updater)

        self.add(dots, membrane, top_tube, bottom_tube, speaker)

        animations = [self.time_tracker.animate.set_value(animation_length * 2), Homotopy(homotopy=self.vibration_func, mobject=membrane)]

        self.play(*animations, run_time=animation_length, rate_func=linear)


    def vibration_func(self, x, y, z, time):
        t = self.time_tracker.get_value()
        # t = time
        displacement = 0
        offset = self.sound_wave(x, y, z, t, True)

        # Used to normalize the membrane to a greater height
        total_time_amplitude = 0

        for i in range(5):
            if not i == 0: # Only allow natural number values of i
                # Find ith force response
                mode_shape = self.ith_mode_shape(y-membrane_top_y, i)
                time_displacement, time_amplitude = self.ith_time_shape(t, i, offset)

                total_time_amplitude += time_amplitude

                # Update displacement
                ith_displacement = mode_shape * time_displacement
                displacement += ith_displacement

        normalizing_amplitude = amplitude / total_time_amplitude
        
        new_x = x + normalizing_amplitude * displacement

        return (new_x, y, z)

    
    def sound_wave(self, x, y, z, t, return_offset = False):
        if not return_offset:
            displacement = sound_amplitude * math.sin(sound_frequency * (x - sound_velocity * t * time_scale))

            new_x = x + displacement
            return new_x, y, z
        else:
            # Initialize variables
            offset = 0
            epsilon = 0.01
            displacement = math.inf

            # Scan values of offset
            while(displacement > epsilon):
                offset += epsilon
                displacement = sound_amplitude * math.sin(sound_frequency * (x - sound_velocity * (t-offset) * time_scale))
            return offset

    
    def vibration_frequency(self, mode_shape):
        return mode_shape * PI / length * (stress/rho) ** 0.5

    def ith_mode_shape(self, x, i):
        # Normalized mode shape with i antinodes
        displacement = (2/(rho * length)) ** 0.5 * math.sin(i * math.pi * x / length)

        return displacement

    def ith_time_shape(self, t, i, offset = 0):
        # offset is the offset of the sound wave when it hits the membrane('s resting shape for simplicity)

        # ith vibration frequency
        curr_freq = self.vibration_frequency(i)

        # Constants which come from the magic wizard of long derivation I can't be bothered
        # to go through again and figure out where these constants are from
        constants = sound_amplitude * (2 / (rho * length)) ** 0.5 / (2 * rho * curr_freq)

        # Parts of the force response that add.subtract sound_frequency and curr_freq
        # Split up mostly for readability, although this covers the entire width of the screen 
        Duhamels_integral_subtract = (math.sin((sound_frequency - 2 * curr_freq) * t + offset) - math.sin(offset - curr_freq)) / (sound_frequency - curr_freq)
        Duhamels_integral_add = (math.sin((sound_frequency + 2 * curr_freq) * t + offset) - math.sin(offset + curr_freq)) / (sound_frequency + curr_freq)

        force_response = Duhamels_integral_subtract - Duhamels_integral_add # These are named weirdly but I do want to add the "subtract" and subtract the "add"

        time_displacement = constants * force_response

        return time_displacement, constants
