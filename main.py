import os
import re
import pandas
import sys
from PIL import Image
from PIL.ExifTags import TAGS

from imgtotempmat import *


def parse_filename(filename):    
    base_name = os.path.basename(filename)
    
    pattern = r'(.+)_(.+)_(.+)_(.+)\.csv'
    match = re.match(pattern, base_name)

    if match:        
        return match.groups()
    else:
        return None

def main():
    image_path = sys.argv[0]
    points_csv_path = sys.argv[1]
        
    file_name, min_val, max_val, module_index = parse_filename(points_csv_path)

    if not file_name:
        print(f"Skipping {points_csv_path}: cannot parse filename")
        return
    
    print(f"\nProcessing: {points_csv_path}")
    print(f"  Module: {module_index}, Image: {file_name}, Range: [{min_val}, {max_val}]")


    min_temperature = float(min_val)
    max_temperature = float(max_val)

    original_image = cv2.imread(image_path)
    temperature_matrix = imgtotempmat(image_path, min_temperature, max_temperature)

    image_with_text = original_image

    points = pandas.read_csv(points_csv_path)    
    for index, point in points.iterrows():
        point_x = point["Pixel_X"]
        point_y = point["Pixel_Y"]
        temperature = temperature_matrix[point_y, point_x]
        print(f"Point ID {point["Point_ID"]} X Y {point_x} {point_y} Temperature {temperature}")
        color = (255, 0, 0)
        image_with_text = cv2.putText(image_with_text, f"{"{:.2f}".format(temperature)}", (point_x, point_y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 1)
        image_with_text = cv2.circle(image_with_text, (point_x, point_y), 2, (0, 255, 0))

    cv2.imwrite(os.path.splitext(image_path)[0] + "_temp.jpg", image_with_text)



if __name__ == "__main__":
    main()
