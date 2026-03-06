
import numpy as np
import cv2
import pyzed.sl as sl


class ZEDCamera:
    """ZED camera wrapper class"""
    
    def __init__(self, camera_id, serial_number=None, position_name="unknown", resolution_mode="HD1080"):
        """
        Initialize ZED camera
        
        Args:
            camera_id: camera ID
            serial_number: camera serial number
            position_name: camera position name
            resolution_mode: 'HD720', 'HD1080', or 'HD2K'
        """
        self.camera_id = camera_id
        self.serial_number = serial_number
        self.position_name = position_name
        self.zed = sl.Camera()
        
        # Configuration parameters
        init_params = sl.InitParameters()
        
        if resolution_mode == "HD2K":
            init_params.camera_resolution = sl.RESOLUTION.HD2K  # 2208x1242
            init_params.camera_fps = 15
        elif resolution_mode == "HD1080":
            init_params.camera_resolution = sl.RESOLUTION.HD1080  # 1920x1080
            init_params.camera_fps = 15
        else:
            init_params.camera_resolution = sl.RESOLUTION.HD720  # 1280x720
            init_params.camera_fps = 15
        
        init_params.depth_mode = sl.DEPTH_MODE.NONE  # Disable depth to save bandwidth
        init_params.coordinate_units = sl.UNIT.METER
        init_params.coordinate_system = sl.COORDINATE_SYSTEM.RIGHT_HANDED_Y_UP
        
        # Configure camera input
        if serial_number:
            init_params.set_from_serial_number(serial_number)
        else:
            try:
                init_params.input.set_from_camera_id(camera_id)
            except AttributeError:
                try:
                    init_params.camera_device_id = camera_id
                except AttributeError:
                    pass
        
        # Open camera
        err = self.zed.open(init_params)
        if err != sl.ERROR_CODE.SUCCESS:
            raise RuntimeError(f"Failed to open ZED camera {position_name}: {err}")
        
        # Adjust camera settings for better image quality
        self.zed.set_camera_settings(sl.VIDEO_SETTINGS.BRIGHTNESS, 4)
        self.zed.set_camera_settings(sl.VIDEO_SETTINGS.CONTRAST, 4)
        self.zed.set_camera_settings(sl.VIDEO_SETTINGS.SATURATION, 4)
        self.zed.set_camera_settings(sl.VIDEO_SETTINGS.SHARPNESS, 4)
        self.zed.set_camera_settings(sl.VIDEO_SETTINGS.GAMMA, 5)
        
        # Auto exposure and white balance
        self.zed.set_camera_settings(sl.VIDEO_SETTINGS.AEC_AGC, 1)
        self.zed.set_camera_settings(sl.VIDEO_SETTINGS.WHITEBALANCE_AUTO, 1)
        
        # Get camera info
        self.camera_info = self.zed.get_camera_information()
        self.calibration_params = self.camera_info.camera_configuration.calibration_parameters
        
        # Extract left camera intrinsics
        self.camera_matrix = self._get_camera_matrix()
        self.dist_coeffs = self._get_distortion_coeffs()
        
        res = self.camera_info.camera_configuration.resolution
        print(f"ZED {position_name} (SN: {self.camera_info.serial_number}) opened - Resolution: {res.width}x{res.height}")
        
    def _get_camera_matrix(self):
        """Get camera intrinsic matrix"""
        params = self.calibration_params.left_cam
        return np.array([
            [params.fx, 0, params.cx],
            [0, params.fy, params.cy],
            [0, 0, 1]
        ], dtype=np.float32)
    
    def _get_distortion_coeffs(self):
        """Get distortion coefficients"""
        params = self.calibration_params.left_cam
        return np.array([params.disto[0], params.disto[1], params.disto[2], 
                        params.disto[3], params.disto[4]], dtype=np.float32)
    
    def grab_image(self):
        """Grab image"""
        image = sl.Mat()
        runtime_params = sl.RuntimeParameters()
        
        if self.zed.grab(runtime_params) == sl.ERROR_CODE.SUCCESS:
            self.zed.retrieve_image(image, sl.VIEW.LEFT)
            return image.get_data()[:, :, :3]
        return None
    
    def close(self):
        """Close camera"""
        self.zed.close()

def main():
    """Main function"""
    
    # Initialize cameras
    cameras = {}
    try:
        print("\nInitializing cameras...")
        resolution_mode = "HD720"
        # Use serial numbers
        # cameras['left'] = ZEDCamera(0, serial_number=14135921, position_name='left', resolution_mode=resolution_mode)
        #cameras['center'] = ZEDCamera(1, serial_number=16471270, position_name='center', resolution_mode=resolution_mode)
        cameras['right'] = ZEDCamera(2, serial_number=19372172, position_name='right', resolution_mode=resolution_mode)
        
        # Wait for cameras to stabilize
        print("\nWaiting for cameras to stabilize (3 seconds)...")
        time.sleep(3)
        i = 0
        image = sl.Mat()
        runtime_parameters = sl.RuntimeParameters()
        while i < 50:
            # Grab an image, a RuntimeParameters object must be given to grab()
            if cameras['right'].zed.grab(runtime_parameters) == sl.ERROR_CODE.SUCCESS:
                # A new image is available if grab() returns ERROR_CODE.SUCCESS
                cameras['right'].zed.retrieve_image(image, sl.VIEW.LEFT) # Get the left image
                timestamp = cameras['right'].zed.get_timestamp(sl.TIME_REFERENCE.IMAGE)  # Get the image timestamp
                print("Image resolution: {0} x {1} || Image timestamp: {2}\n".format(image.get_width(), image.get_height(), timestamp.get_milliseconds()))
                i = i + 1

        
    finally:
        for camera in cameras.values():
            camera.close()
        cv2.destroyAllWindows()
        print("\nCameras closed")


if __name__ == '__main__':
    main()
