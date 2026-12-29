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

cv2.drawContours(table_mask, [table_hull], -1, 255, -1)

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

# Ignore the objects outside the pool table
red_mask = cv2.bitwise_and(red_mask, table_mask)
yellow_mask = cv2.bitwise_and(yellow_mask, table_mask)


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

            x = int(x)
            y = int(y)
            radius = int(radius)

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

# Display the number of balls detected
print("Red balls detected:", len(red_balls))
print("Yellow balls detected:", len(yellow_balls))
print("Total:", len(red_balls) + len(yellow_balls))

# Display the final image
cv2.imshow("1.Table Mask", table_mask)
cv2.imshow("2.Red Mask", red_mask)
cv2.imshow("3.Yellow Mask", yellow_mask)
cv2.imshow("4.Detected Balls", result)

# Wait for a key press before closing all windows
cv2.waitKey(0)
cv2.destroyAllWindows()