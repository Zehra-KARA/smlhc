import cv2
import mediapipe as mp
import numpy as np

mp_face_mesh = mp.solutions.face_mesh

def get_head_pose(img):
    h, w = img.shape[:2]

    with mp_face_mesh.FaceMesh(
        static_image_mode=False,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    ) as face_mesh:

        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)

        if not results.multi_face_landmarks:
            return None

        landmarks = results.multi_face_landmarks[0].landmark

        # Önemli noktalar
        nose = landmarks[1]
        left_eye = landmarks[33]
        right_eye = landmarks[263]
        chin = landmarks[152]

        face_2d = []
        face_3d = []

        key_points = [nose, left_eye, right_eye, chin]

        for lm in key_points:
            x, y = int(lm.x * w), int(lm.y * h)
            face_2d.append([x, y])
            face_3d.append([x, y, lm.z])

        face_2d = np.array(face_2d, dtype=np.float64)
        face_3d = np.array(face_3d, dtype=np.float64)

        focal_length = w
        cam_matrix = np.array([
            [focal_length, 0, w / 2],
            [0, focal_length, h / 2],
            [0, 0, 1]
        ])

        dist = np.zeros((4, 1))

        success, rot_vec, trans = cv2.solvePnP(
            face_3d, face_2d, cam_matrix, dist
        )

        rmat, _ = cv2.Rodrigues(rot_vec)
        angles = cv2.RQDecomp3x3(rmat)[0]
        pitch, yaw, roll = angles

        return pitch, yaw, roll
