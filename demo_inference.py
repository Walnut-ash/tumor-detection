
import sys
import os

print("Starting demo script...", flush=True)

try:
    import cv2
    print(f"OpenCV version: {cv2.__version__}", flush=True)
except ImportError as e:
    print(f"Failed to import cv2: {e}", flush=True)
    sys.exit(1)

try:
    import torch
    print(f"Torch version: {torch.__version__}", flush=True)
except ImportError as e:
    print(f"Failed to import torch: {e}", flush=True)

# Ensure current directory is in python path
sys.path.append(os.getcwd())

from ultralytics import YOLO

def run_demo(weights_path, image_dir, output_dir='demo_results'):
    """
    Load a trained model and run inference on all images in a directory.
    """
    if not os.path.exists(weights_path):
        print(f"Error: Weights file not found at {weights_path}", flush=True)
        return

    if not os.path.exists(image_dir):
        print(f"Error: Image directory not found at {image_dir}", flush=True)
        return

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    try:
        print(f"Loading model from {weights_path}...", flush=True)
        model = YOLO(weights_path)
        
        # Get all images
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp']
        image_files = [f for f in os.listdir(image_dir) if os.path.splitext(f)[1].lower() in image_extensions]
        
        if not image_files:
            print(f"No images found in {image_dir}", flush=True)
            return

        print(f"Found {len(image_files)} images. Running inference...", flush=True)

        for img_file in image_files:
            image_path = os.path.join(image_dir, img_file)
            print(f"\nProcessing {img_file}...", flush=True)
            
            # Run inference with low confidence threshold to see if anything is detected
            results = model(image_path, conf=0.1)
            
            # Process results
            for result in results:
                boxes = result.boxes
                
                print(f"Detected {len(boxes)} objects:", flush=True)
                if boxes is not None:
                    for box in boxes:
                        cls_id = int(box.cls[0])
                        conf = float(box.conf[0])
                        if hasattr(model, 'names'):
                            cls_name = model.names[cls_id]
                        else:
                            cls_name = str(cls_id)
                        print(f"- {cls_name}: {conf:.2f}", flush=True)

                # Save result image
                res_plotted = result.plot()
                output_path = os.path.join(output_dir, img_file)
                cv2.imwrite(output_path, res_plotted)
                print(f"Result saved to {output_path}", flush=True)

    except Exception as e:
        print(f"An error occurred: {e}", flush=True)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Choose a weights file
    weights_file = r'ultralytics/runs/train/DyUpSample-AdamW/weights/best.pt'
    
    # Choose image directory
    image_dir = r'example'
    
    run_demo(weights_file, image_dir)
