import cv2
import numpy as np
from table_detector import detect_table
from virtual_table import create_virtual_table

image_name = input("Enter the image name: ")

image = cv2.imread("images/" + image_name)

if image is None:
    print("error: image couldn't be loaded")
    exit()

# Get the height and width of the image
height, width = image.shape[:2]

# Resize the image to 700px in height keeping the same proportions
scale = 700 / height
image = cv2.resize(image, (int(width * scale), 700))

# Create a copy of the image to draw on
result = image.copy()

# Call the function from table_detector.py to get all detected balls
red_balls, yellow_balls, white_balls, black_balls = detect_table(image)

# Store the four selected points
points = []


# Allow the user to select points on the image manually, later on I hope for this to be detected 
# automatically, for now selecting manually is enough 
def select_point(event, x, y, flags, param):

    if event == cv2.EVENT_LBUTTONDOWN:

        # Only allow four points to be selected
        if len(points) < 4:

            points.append((x, y))

            # Draw a red dot on the selected point
            cv2.circle(result, (x, y), 5, (0, 0, 255), -1)

            # Display the number of each selected point
            cv2.putText(
                result,
                str(len(points)),
                (x + 10, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            print("Point", len(points), "X =", x, "Y =", y)

            # Draw a blue line between the current and previous point
            if len(points) > 1:
                cv2.line(
                    result,
                    points[-2],
                    points[-1],
                    (255, 0, 0),
                    2
                )

            # Connect the last point to the first point
            if len(points) == 4:

                cv2.line(
                    result,
                    points[3],
                    points[0],
                    (255, 0, 0),
                    2
                )

                print("All four points selected")
                print(points)


# I needed a way to correct the perspective from the ball coordination
def transform_balls(balls, matrix):

    transformed_balls = []

    for x, y, radius in balls:

        # Convert ball coordinates to np.float32 as it is required by opencv
        ball = np.float32([[[x, y]]])

        transformed_ball = cv2.perspectiveTransform(
            ball, matrix
        )

        # Retrieve new x and y coordinates
        new_x = int(transformed_ball[0][0][0])
        new_y = int(transformed_ball[0][0][1])
        transformed_balls.append((new_x, new_y))

    return transformed_balls


# Highlight the balls 
def draw_balls(image, balls, colour, name):

    for x, y in balls:

        cv2.circle(image, (x, y), 15, colour, 2)
        cv2.circle(image, (x, y), 3, (255, 255, 255), -1)

        print(name, "ball: X =", x, "Y =", y)


# Convert tangled image of the pool table into an overhead view
def correct_perspective():

    # Convert the four selected points into a NumPy array
    source_points = np.float32(points)

    destination_points = np.float32([
        [0, 0],
        [499, 0],
        [499, 499],
        [0, 499]
    ])

    matrix = cv2.getPerspectiveTransform(
        source_points, destination_points
    )

    corrected_image = cv2.warpPerspective(
        image, matrix, (500, 1000)
    )

    transformed_red = transform_balls(red_balls, matrix)
    transformed_yellow = transform_balls(yellow_balls, matrix)
    transformed_white = transform_balls(white_balls, matrix)
    transformed_black = transform_balls(black_balls, matrix)

    print("Transformed coordinates")

    # Draw all detected balls on the corrected image
    draw_balls(
        corrected_image,
        transformed_red,
        (0, 0, 255),
        "Red"
    )

    draw_balls(
        corrected_image,
        transformed_yellow,
        (0, 255, 255),
        "Yellow"
    )

    draw_balls(
        corrected_image,
        transformed_white,
        (255, 0, 0),
        "White"
    )

    draw_balls(
        corrected_image,
        transformed_black,
        (255, 0, 255),
        "Black"
    )

    # Resize the corrected image so it fits on my screen
    display_image = cv2.resize(corrected_image, (350, 700))

    cv2.imshow("Corrected Perspective", display_image)

    #Need to pass the transformed all coordinates to virtual_table.py to recreate the pool table
    virtual_table = create_virtual_table(
        transformed_red,
        transformed_yellow,
        transformed_white,
        transformed_black
    )
    
    virtual_display = cv2.resize(
        virtual_table, (370, 700)
    )

    # Display virtual pool table
    cv2.imshow("Virtual Pool Table", virtual_display)

    print("Perspective correction successful")
    print("Transformation matrix:")
    print(matrix)


# Create a window and listen for mouse clicks
cv2.namedWindow("Pool Table")

cv2.setMouseCallback("Pool Table", select_point)

while True:

    cv2.imshow("Pool Table", result)

    # Check if a key has been pressed every 20 milliseconds
    key = cv2.waitKey(20) & 0xFF

    # Temporary shortcut to test my first table (pool_table.jpg) instead of selecting points manually
    if key == ord("t"):
        points.clear()
        points.extend([
            (142, 48),
            (399, 49),
            (457, 188),
            (75, 186)
        ])

        correct_perspective()

    # Press R to reset the selected points
    if key == ord("r"):
        points.clear()
        result = image.copy()
        print("Points reset")

    # Press P to apply perspective correction
    if key == ord("p"):

        if len(points) == 4:
            correct_perspective()
        else:
            print("Please select all four points first")

    # Press Q to close the program
    if key == ord("q"):
        break

cv2.destroyAllWindows()