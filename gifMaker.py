import os
import sys
import glob
import imageio.v2 as imageio
from PIL import Image
import argparse

def create_gif_from_images(image_folder, output_path=None, pattern="*.jpg", duration=0.5, loop=0, sort=True):
    """
    Create a GIF from images in a folder
    
    Parameters:
    - image_folder: path to folder containing images
    - output_path: path for output GIF (if None, saves in image_folder as "output.gif")
    - pattern: file pattern to match (default: "*.jpg")
    - duration: time between frames in seconds (default: 0.5)
    - loop: number of loops (0 = infinite, default: 0)
    - sort: sort images alphabetically (default: True)
    """
    
    # Get all images matching pattern
    image_paths = glob.glob(os.path.join(image_folder, pattern))
    
    if not image_paths:
        print(f"No images found matching pattern '{pattern}' in {image_folder}")
        return
    
    # Sort images if requested
    if sort:
        image_paths.sort()
    
    print(f"Found {len(image_paths)} images")
    
    # Set output path
    if output_path is None:
        output_path = os.path.join(image_folder, "output.gif")
    
    # Read images
    images = []
    for i, path in enumerate(image_paths):
        print(f"Processing image {i+1}/{len(image_paths)}: {os.path.basename(path)}")
        try:
            # Read image and convert to RGB (removing alpha channel if present)
            img = Image.open(path)
            if img.mode in ('RGBA', 'LA', 'P'):
                # Convert to RGB if image has alpha channel
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                if img.mode in ('RGBA', 'LA'):
                    rgb_img.paste(img, mask=img.split()[-1])
                else:
                    rgb_img.paste(img)
                images.append(rgb_img)
            else:
                images.append(img)
        except Exception as e:
            print(f"Error processing {path}: {e}")
    
    if not images:
        print("No valid images to process")
        return
    
    # Save as GIF
    print(f"\nCreating GIF: {output_path}")
    print(f"Duration per frame: {duration}s, Loop: {'infinite' if loop == 0 else loop}")
    
    # Save first image with append_images for better performance
    images[0].save(
        output_path,
        save_all=True,
        append_images=images[1:],
        duration=int(duration * 1000),  # Convert to milliseconds
        loop=loop,
        optimize=False
    )
    
    print(f"GIF created successfully: {output_path}")
    return output_path

def create_gif_from_list(image_paths, output_path, duration=0.5, loop=0):
    """
    Create a GIF from a list of image paths
    
    Parameters:
    - image_paths: list of paths to images
    - output_path: path for output GIF
    - duration: time between frames in seconds (default: 0.5)
    - loop: number of loops (0 = infinite, default: 0)
    """
    
    if not image_paths:
        print("No image paths provided")
        return
    
    print(f"Processing {len(image_paths)} images")
    
    # Read images
    images = []
    for i, path in enumerate(image_paths):
        print(f"Processing image {i+1}/{len(image_paths)}: {os.path.basename(path)}")
        try:
            img = Image.open(path)
            if img.mode in ('RGBA', 'LA', 'P'):
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                if img.mode in ('RGBA', 'LA'):
                    rgb_img.paste(img, mask=img.split()[-1])
                else:
                    rgb_img.paste(img)
                images.append(rgb_img)
            else:
                images.append(img)
        except Exception as e:
            print(f"Error processing {path}: {e}")
    
    if not images:
        print("No valid images to process")
        return
    
    # Save as GIF
    print(f"\nCreating GIF: {output_path}")
    images[0].save(
        output_path,
        save_all=True,
        append_images=images[1:],
        duration=int(duration * 1000),
        loop=loop,
        optimize=False
    )
    
    print(f"GIF created successfully: {output_path}")
    return output_path

def create_gif_with_fps(image_folder, output_path=None, pattern="*.jpg", fps=10, loop=0):
    """
    Create a GIF with specified FPS (frames per second)
    
    Parameters:
    - image_folder: path to folder containing images
    - output_path: path for output GIF
    - pattern: file pattern to match
    - fps: frames per second (default: 10)
    - loop: number of loops (0 = infinite)
    """
    duration = 1.0 / fps  # Convert FPS to duration per frame
    return create_gif_from_images(image_folder, output_path, pattern, duration, loop)

def main():
    parser = argparse.ArgumentParser(description='Create GIF from images')
    parser.add_argument('input', help='Input folder path or image pattern (e.g., "folder/*.jpg")')
    parser.add_argument('-o', '--output', help='Output GIF path (default: input_folder/output.gif)')
    parser.add_argument('-d', '--duration', type=float, default=0.5, 
                        help='Duration per frame in seconds (default: 0.5)')
    parser.add_argument('-f', '--fps', type=float, 
                        help='Frames per second (overrides duration if specified)')
    parser.add_argument('--loop', type=int, default=0, 
                        help='Number of loops (0 = infinite, default: 0)')
    parser.add_argument('--pattern', default='*.jpg', 
                        help='Image pattern (default: *.jpg)')
    parser.add_argument('--no-sort', action='store_true', 
                        help='Disable alphabetical sorting')
    
    args = parser.parse_args()
    
    # Check if input is a folder or pattern
    if os.path.isdir(args.input):
        # Input is a folder
        image_folder = args.input
        pattern = args.pattern
        
        # Set duration based on fps or duration argument
        if args.fps:
            duration = 1.0 / args.fps
            print(f"Using FPS: {args.fps} (duration: {duration:.3f}s per frame)")
        else:
            duration = args.duration
            print(f"Using duration: {duration}s per frame")
        
        # Create GIF
        create_gif_from_images(
            image_folder, 
            args.output, 
            pattern, 
            duration, 
            args.loop,
            sort=not args.no_sort
        )
    else:
        # Input might be a pattern with wildcards
        image_paths = glob.glob(args.input)
        if image_paths:
            if not args.no_sort:
                image_paths.sort()
            
            # Set output path
            output_path = args.output
            if not output_path:
                output_path = os.path.join(os.path.dirname(image_paths[0]), "output.gif")
            
            # Set duration
            if args.fps:
                duration = 1.0 / args.fps
            else:
                duration = args.duration
            
            create_gif_from_list(image_paths, output_path, duration, args.loop)
        else:
            print(f"No files found matching: {args.input}")

if __name__ == "__main__":
    # Example usage without command line arguments
    if len(sys.argv) > 1:
        main()
    else:
        # Example: Create GIF from all jpg files in current folder
        print("Example: Creating GIF from current folder")
        create_gif_from_images(".", duration=0.3)
        
        print("\n" + "="*50)
        print("Command line usage examples:")
        print("  python gif_creator.py /path/to/images")
        print("  python gif_creator.py /path/to/images -d 0.2")
        print("  python gif_creator.py /path/to/images -f 15")
        print("  python gif_creator.py '/path/to/images/*.png' -o animation.gif")
        print("  python gif_creator.py /path/to/images --pattern '*.png' --loop 3")