import modal
import os

app = modal.App("data-uploader")
vol = modal.Volume.from_name("radio-data-vol")

@app.function(volumes={"/data": vol}, timeout=1800)
def upload_data():
    print("Volume is ready. Data is already mounted via add_local_dir in the image if we used that, but for a Volume, we use modal volume put.")
    # This is just a placeholder to ensure the app can access the volume.
    # To actually fill the volume from the CLI:
    # modal volume put radio-data-vol data /
    pass

if __name__ == "__main__":
    print("To fill the volume, run this in your terminal:")
    print("modal volume put radio-data-vol data /")
