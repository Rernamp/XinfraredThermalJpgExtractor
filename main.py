import os
import re
import pandas
import sys
import numpy as np
import cv2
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

def read_minmax_file(image_path):
    """Reads min and max temperature from txt file with _minmax suffix"""
    base_path = os.path.splitext(image_path)[0]  # remove .jpg
    minmax_path = base_path + '_minmax.txt'
    
    if not os.path.exists(minmax_path):
        print(f"Warning: Minmax file not found: {minmax_path}")
        return None, None
    
    with open(minmax_path, 'r') as f:
        lines = f.readlines()
        if len(lines) >= 2:
            min_temp = float(lines[0].strip())
            max_temp = float(lines[1].strip())
            return min_temp, max_temp
        else:
            print(f"Warning: Minmax file has insufficient lines: {minmax_path}")
            return None, None

def main():
    print(sys.argv)
    image_path = sys.argv[1]
    points_csv_path = sys.argv[2]
    title = ""
    if len(sys.argv) >= 4:
        title = sys.argv[3]
        
    file_name = os.path.basename(image_path)
    
    # Read min and max from _minmax.txt file
    min_temperature, max_temperature = read_minmax_file(image_path)
    
    if min_temperature is None or max_temperature is None:
        print(f"Error: Could not read min/max values for {image_path}")
        return
    
    print(f"\nProcessing: {points_csv_path}")
    print(f"  Image: {file_name}")
    print(f"  Temperature range from minmax file: [{min_temperature}, {max_temperature}]")

    original_image = cv2.imread(image_path)
    original_image.max(axis=0)
    temperature_matrix = imgtotempmat(image_path, min_temperature, max_temperature)

    image_with_text = original_image

    result_folder = os.path.join(os.path.dirname(image_path), "result")
    if not os.path.exists(result_folder):
        os.makedirs(result_folder)
    
    points = pandas.read_csv(points_csv_path)    

    # Create list to store point data
    point_data = []

    text_color = (255, 0, 0)
    for index, point in points.iterrows():
        point_id = point["Point_ID"]
        point_x = point["Pixel_X"]
        point_y = point["Pixel_Y"]
        temperature = temperature_matrix[point_y, point_x]        
        
        # Store point data
        point_data.append({
            'Point_ID': point_id,
            'Pixel_X': point_x,
            'Pixel_Y': point_y,
            'Temperature': temperature
        })
        
        # print(f"Point ID {point["Point_ID"]} X Y {point_x} {point_y} Temperature {temperature}")
        image_with_text = cv2.putText(image_with_text, f"{temperature:.2f}", (point_x, point_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color, 1)
        image_with_text = cv2.circle(image_with_text, (point_x, point_y), 2, (0, 255, 0))

    image_with_text = cv2.putText(image_with_text, f"{file_name}", (0, image_with_text.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)

    
    cv2.imwrite(os.path.join(result_folder, file_name), image_with_text)

    # Save point data as linear CSV
    result_df = pandas.DataFrame(point_data)
    result_df.to_csv(os.path.join(result_folder, f"{os.path.basename(image_path)}_points.csv"), index=False)
    
    print(f"Saved {len(point_data)} points to CSV file")



if __name__ == "__main__":
    main()