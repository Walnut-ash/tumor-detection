
import sys
import os

# Ensure current directory is in python path
sys.path.append(os.getcwd())

try:
    from ultralytics import YOLO
    import torch

    # Path to the custom model config
    model_cfg = r'ultralytics/cfg/models/NeuroLite-YOLO/NeuroLite-YOLO.yaml'
    
    print(f"Loading model from {model_cfg}...")
    model = YOLO(model_cfg)
    
    print("Model loaded successfully!")
    print("\nModel Info:")
    model.info()
    
    # Create a dummy input to check forward pass
    print("\nRunning a dummy forward pass...")
    dummy_input = torch.randn(1, 3, 640, 640)
    results = model(dummy_input)
    print("Forward pass successful!")
    print(f"Output shape: {len(results)}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
