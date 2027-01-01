import cv2
import numpy as np


# Create a virtual pool table using the transformed ball coordinates
def create_virtual_table(red_balls, yellow_balls, white_balls, black_balls):

    # Set the table dimensions using the same proportions as the corrected image
    width = 500
    height = 1000
    border = 30

    # Create a blank image allowing extra space for the borders on each side
    table = np.zeros(
        (height + border * 2, width + border * 2, 3),
        dtype=np.uint8
    )

    # Fill the image with brown to represent the wooden frame
    table[:] = (30, 70, 110)

    # Draw a green rectangle to represent the playing surface
    cv2.rectangle(
        table,
        (border, border),
        (width + border, height + border),
        (40, 140, 50),
        -1
    )

    # Set the coordinates of the six pockets
    pockets = [
        (0, 0),
        (width, 0),
        (0, height // 2),
        (width, height // 2),
        (0, height),
        (width, height)
    ]

    # Draw each pocket as a black circle
    for x, y in pockets:

        cv2.circle(
            table,
            (x + border, y + border),
            22,
            (0, 0, 0),
            -1
        )

    # Draw the balls using their transformed coordinates and colour
    def draw_balls(balls, colour):

        for x, y in balls:

            # Add the border to the coordinates to account for the wooden frame
            cv2.circle(
                table,
                (x + border, y + border),
                12,
                colour,
                -1
            )

    # Draw all detected balls using the same radius
    draw_balls(red_balls, (0, 0, 255))
    draw_balls(yellow_balls, (0, 255, 255))
    draw_balls(white_balls, (255, 255, 255))
    draw_balls(black_balls, (0, 0, 0))

    return table