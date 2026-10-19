import cv2
import numpy as np
from torchvision.datasets import ImageFolder

train_set = ImageFolder(root='Data/food-101/train')
val_set = ImageFolder(root='Data/food-101/val')

print(train_set.classes)
print(val_set.classes)

# img = cv2.imread('Data/food-101/train/apple_pie/23893.jpg')

# cv2.imshow('Image', img)

def rescaleimage(img, scale=0.75):
    height = int(img.shape[0] * scale)
    width = int(img.shape[1] * scale)

    dimensions = (width, height)

    return cv2.resize(img, dimensions, interpolation=cv2.INTER_AREA)


# cv2.imshow('Resized Image', rescaleimage(img))
# dim = (500, 500, 3)

# blank = np.zeros(dim, dtype='uint8')
# blank[200:300, 200:300, :] = 255
# cv2.rectangle(blank, (200, 0), (300, 300), (0, 255, 0), thickness=2)
# cv2.imshow('Rectangle', blank)

# cv2.putText(blank, 'Hello World', (225, 225), cv2.FONT_HERSHEY_TRIPLEX, 1.0, (0, 255, 0), 1)
# cv2.imshow('Text', blank)

# gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
# cv2.imshow('Gray', gray)

# blur = cv2.GaussianBlur(img, (3, 3), cv2.BORDER_DEFAULT)
# cv2.imshow('Blur', blur)

cv2.waitKey(0)
cv2.destroyAllWindows()
