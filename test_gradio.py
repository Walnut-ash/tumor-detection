
import gradio as gr
import time

print("Starting test_gradio.py...", flush=True)

def greet(name):
    return "Hello " + name

demo = gr.Interface(fn=greet, inputs="text", outputs="text")

if __name__ == "__main__":
    print("Launching demo...", flush=True)
    try:
        demo.launch(server_name="127.0.0.1")
        print("Demo launched. Blocking...", flush=True)
        # Keep it alive just in case launch returns
        while True:
            time.sleep(1)
    except Exception as e:
        print(f"Error launching demo: {e}", flush=True)
