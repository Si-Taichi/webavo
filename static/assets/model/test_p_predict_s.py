import predict as p

vis_path = r"C:\Users\space\Desktop\avo\avocado\data_split_b2_2\test\1\image_NIR_6_2025_11_12_1762940037_rot45.jpg"
nir_path = r"C:\Users\space\Desktop\avo\avocado\data_split_b2_2\test\1\image_VIS_6_2025_11_12_1762940037_rot45.jpg"
model_path = r"C:\Users\space\Desktop\avo\avocado\models2\best_model6.pth"
classes = [str(i) for i in range(1, 8)]

label, conf = p.predict(vis_path, nir_path, model_path, classes)
print(f"Predicted day: {label}, confidence {conf:.2f}")
