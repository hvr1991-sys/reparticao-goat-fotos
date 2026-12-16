import cv2, json, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
opt = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path="face_landmarker.task"),
      running_mode=vision.RunningMode.VIDEO, num_faces=3, min_face_detection_confidence=0.3)
lm = vision.FaceLandmarker.create_from_options(opt)
cap = cv2.VideoCapture("low.mp4"); i = 0; out = []
while True:
    ok, fr = cap.read()
    if not ok: break
    t = i / 10
    r = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), int(t * 1000))
    fs = []
    for f in r.face_landmarks:
        xs = [p.x for p in f]; ys = [p.y for p in f]
        h = max(ys) - min(ys)
        mouth = abs(f[13].y - f[14].y) / max(h, 1e-6)
        fs.append(dict(x=sum(xs)/len(xs), y=min(ys), h=h, m=mouth))
    out.append(dict(t=t, f=fs)); i += 1
json.dump(out, open("faces.json", "w"))
print(i)
