import os
import re
import pandas
import sys
import numpy as np
from PIL import Image
from PIL.ExifTags import TAGS

from imgtotempmat import *


def parse_filename(filename):    
    base_name = os.path.basename(filename)
    
    pattern = r'(.+)_(.+)_(.+)_(.+)\.jpg'
    match = re.match(pattern, base_name)

    if match:        
        return match.groups()
    else:
        return None

def main():
    print(sys.argv)
    image_path = sys.argv[1]
    points_csv_path = sys.argv[2]
    title = "Module"
    if len(sys.argv) >= 4:
        title = sys.argv[3]
        
    file_name, min_val, max_val, module_index = parse_filename(image_path)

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

    result_folder = os.path.join(os.path.dirname(image_path), "result")
    if not os.path.exists(result_folder):
        os.makedirs(result_folder)
    
    points = pandas.read_csv(points_csv_path)        

    rows_count = 8
    column_count = 8
    temperatures = np.zeros([rows_count, column_count])

    text_color = (255, 0, 0)
    for index, point in points.iterrows():
        point_x = point["Pixel_X"]
        point_y = point["Pixel_Y"]
        temperature = temperature_matrix[point_y, point_x]
        # print(f"Point ID {point["Point_ID"]} X Y {point_x} {point_y} Temperature {temperature}")
        image_with_text = cv2.putText(image_with_text, f"{"{:.2f}".format(temperature)}", (point_x, point_y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, text_color, 1)
        image_with_text = cv2.circle(image_with_text, (point_x, point_y), 2, (0, 255, 0))        
        row_index = index // rows_count
        column_index = index % column_count
        temperatures[row_index, column_index] = temperature

    image_with_text = cv2.putText(image_with_text, f"{title} {module_index}", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 1)

    file_name = os.path.basename(image_path)
    cv2.imwrite(os.path.join(result_folder, file_name), image_with_text)

    np.savetxt(os.path.join(result_folder, f"{os.path.basename(image_path)}.csv"), temperatures, delimiter=",")



if __name__ == "__main__":
    main()
