import cv2
import numpy as np

# Load the pool table image
image = cv2.imread("images/pool_table.JPG")

if image is None:
    print("error: image couldn't be loaded")
    exit()

# Get the height and width of the image 
height, width = image.shape[:2]

print("image loaded successfully")
print("Width:", width)
print("Height:", height)

# The original image I am using is a bit too big, resize it to 700px in height but keep the 
# same proportions
scale = 700 / height
image = cv2.resize(image, (int(width * scale), 700))

# Create copy of the image so I can draw on it without making changes to the originals
result = image.copy()

# Convert to HSV as it is a lot easier to detect colour this way in opencv
hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

# Set the HSV green colour ranges
lower_green = np.array([35, 40, 40])
upper_green = np.array([85, 255, 255])

green_mask = cv2.inRange(hsv, lower_green, upper_green)

# Find the boundaries of the green area
contours, _ = cv2.findContours(
    green_mask,
    cv2.RETR_EXTERNAL,
    cv2.CHAIN_APPROX_SIMPLE
)

if not contours:
    print("No table detected")
    exit()

# The largest green area = pool table
table = max(contours, key=cv2.contourArea)

table_hull = cv2.convexHull(table)
table_mask = np.zeros_like(green_mask)

#Calculate the distance of each pixel from the edge of the table
cv2.drawContours(table_mask, [table_hull], -1, 255, -1)

distance_from_edge = cv2.distanceTransform(
    table_mask, cv2.DIST_L2, 5
)

# Red HSV colour ranges, red needs two ranges because it appears at both ends of HSV scale
lower_red1 = np.array([0, 100, 70])
upper_red1 = np.array([10, 255, 255])

lower_red2 = np.array([165, 100, 70])
upper_red2 = np.array([179, 255, 255])

# Detect red pixels
red_mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
red_mask2 = cv2.inRange(hsv, lower_red2, upper_red2)

# Combine both red marks into a single one
red_mask = cv2.bitwise_or(red_mask1, red_mask2)

# Yellow colour range
lower_yellow = np.array([15, 100, 100])
upper_yellow = np.array([35, 255, 255])

# Detect yellow pixels
yellow_mask = cv2.inRange(hsv, lower_yellow, upper_yellow)

# White colour range
lower_white = np.array([0, 0, 160])
upper_white = np.array([179, 85, 255])

# Detect white pixels
white_mask = cv2.inRange(hsv, lower_white, upper_white)

lower_black = np.array([0, 0, 0])
upper_black = np.array([179, 255, 65])

black_mask = cv2.inRange(hsv, lower_black, upper_black)

# Create a 7x7 kernel
kernel = cv2.getStructuringElement(
    cv2.MORPH_ELLIPSE, (7, 7)
)

# Fill small gaps to fix problems because of reflections and the number on the black ball
black_mask = cv2.morphologyEx(
    black_mask, cv2.MORPH_CLOSE, kernel
)

# Ignore the objects outside the pool table
red_mask = cv2.bitwise_and(red_mask, table_mask)
yellow_mask = cv2.bitwise_and(yellow_mask, table_mask)
white_mask = cv2.bitwise_and(white_mask, table_mask)
black_mask = cv2.bitwise_and(black_mask, table_mask)


# Detect balls based on their colour and store their coordinates
def detect_balls(mask, colour, name):

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    balls = []

    for contour in contours:

        #Get area of each object
        area = cv2.contourArea(contour)

        # Ignore small areas 
        if area > 50:

            # Calculate centre and radius of the balls 
            (x, y), radius = cv2.minEnclosingCircle(contour)

            circle_area = np.pi * radius ** 2

            fill_ratio = area / circle_area

            # Ignore objects that fill less than 40% of the circle
            # I needed this because OpenCV was incorrectly detecting small white dots around the photo
            if fill_ratio < 0.4:
                continue

            x = int(x)
            y = int(y)
            radius = int(radius)

            if name == "Black":

                # Ignore objects too close to the edge to avoid detecting pockets
                if distance_from_edge[y, x] < 1.5 * radius:
                    continue

                other_balls = red_balls + yellow_balls + white_balls

                is_shadow = False

                for ball_x, ball_y, ball_radius in other_balls:

                    distance = np.hypot(
                        x - ball_x, y - ball_y
                    )

                    # Check if the black object is likely to be a shadow of another ball
                    # Allow an extra 10% of the radius
                    if distance < 1.1 * ball_radius:
                        is_shadow = True
                        break

                 # Skip if shadow
                if is_shadow:
                    continue

            # Store ball coordinates
            balls.append((x, y, radius))

            # Draw circle a little bit larger than the detected balls
            cv2.circle(result, (x, y), radius + 3, colour, 2)

            # Draw white dot on center of the ball
            cv2.circle(result, (x, y), 2, (255, 255, 255), -1)

            # Print ball coordinates
            print(name, "ball: X =", x, "Y =", y,
                  "Radius =", radius)

    return balls


# Detect red balls 
red_balls = detect_balls(
    red_mask,
    (0, 0, 255),
    "Red"
)

# Detect yellow balls
yellow_balls = detect_balls(
    yellow_mask,
    (0, 255, 255),
    "Yellow"
)

# Detect the white cue ball
white_balls = detect_balls(
    white_mask,
    (255, 255, 255),
    "White"
)

# Detect the black ball and highlight it in purple
black_balls = detect_balls(
    black_mask,
    (255, 0, 255),
    "Black"
)

# Display the number of balls detected
print("Red balls detected:", len(red_balls))
print("Yellow balls detected:", len(yellow_balls))
print("White balls detected:", len(white_balls))
print("Black balls detected:", len(black_balls))
print("Total:", len(red_balls) + len(yellow_balls) + len(white_balls) + len(black_balls))

# Display the final image
cv2.imshow("1.Table Mask", table_mask)
cv2.imshow("2.Red Mask", red_mask)
cv2.imshow("3.Yellow Mask", yellow_mask)
cv2.imshow("4.Detected Balls", result)
cv2.imshow("5.White Mask", white_mask)
cv2.imshow("6.Black Mask", black_mask)

# Wait for a key press before closing all windows
cv2.waitKey(0)
cv2.destroyAllWindows()