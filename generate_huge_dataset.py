import json
import random

def generate():
    brands_mobile = ["Samsung", "Apple", "Xiaomi", "OnePlus", "Google", "Motorola", "Vivo", "Oppo", "Realme", "Nothing"]
    models_mobile = ["Pro", "Ultra", "Max", "Neo", "Lite", "Plus", "Play", "Edge", "V", "X"]
    
    brands_laptop = ["Apple", "Dell", "HP", "Lenovo", "Asus", "Acer", "MSI", "Razer", "Microsoft"]
    models_laptop = ["Air", "Pro", "XPS", "Spectre", "Zenbook", "Yoga", "ThinkPad", "Victus", "Blade", "Surface"]

    devices = []
    
    # 150 Mobiles
    for i in range(1, 151):
        brand = random.choice(brands_mobile)
        model = f"{brand} {random.choice(models_mobile)} {random.randint(10, 99)}"
        price = random.randint(10000, 160000)
        
        # Consistent scores mapping
        devices.append({
            "id": i,
            "name": model,
            "brand": brand,
            "price": price,
            "category": "mobile",
            "image_url": f"https://picsum.photos/seed/mobile{i}/400/600",
            "camera_score": random.randint(50, 99),
            "performance_score": random.randint(50, 99),
            "battery_score": random.randint(50, 99),
            "multimedia_score": random.randint(50, 99),
            "ui_score": random.randint(50, 99),
            "processor_score": random.randint(50, 99),
            "gpu_score": random.randint(50, 99),
            "screen_size_score": random.randint(50, 99),
            "screen_design": random.choice(["flat", "curved", "folding"]),
            "specs": {
                "display": f"{random.choice([6.1, 6.4, 6.7, 6.8])}\" OLED",
                "processor": f"Snapdragon {random.choice([8, 7, 6])} Gen {random.randint(1,3)}",
                "ram": f"{random.choice([6, 8, 12, 16])}GB",
                "storage": f"{random.choice([128, 256, 512, 1])}GB",
                "battery": f"{random.randint(3500, 6000)}mAh",
                "os": "Android 14" if brand != "Apple" else "iOS 17",
                "weight": f"{random.randint(160, 250)}g"
            }
        })

    # 150 Laptops
    for i in range(151, 301):
        brand = random.choice(brands_laptop)
        model = f"{brand} {random.choice(models_laptop)} {random.randint(13, 17)}"
        if brand == "Apple": model = f"MacBook {random.choice(['Air','Pro'])} {random.randint(13, 16)}"
        price = random.randint(35000, 350000)
        
        devices.append({
            "id": i,
            "name": model,
            "brand": brand,
            "price": price,
            "category": "laptop",
            "image_url": f"https://picsum.photos/seed/laptop{i}/600/400",
            "camera_score": random.randint(40, 95),
            "performance_score": random.randint(60, 99),
            "battery_score": random.randint(50, 99),
            "multimedia_score": random.randint(60, 99),
            "ui_score": random.randint(70, 99),
            "processor_score": random.randint(60, 99),
            "gpu_score": random.randint(40, 99),
            "screen_size_score": random.randint(60, 99),
            "screen_design": random.choice(["clamshell", "2in1", "gaming"]),
            "specs": {
                "display": f"{random.choice([13.3, 14, 15.6, 16, 17.3])}\" Anti-Glare",
                "processor": f"{random.choice(['i5', 'i7', 'i9', 'M1', 'M2', 'M3', 'Ryzen 5', 'Ryzen 7', 'Ryzen 9'])}",
                "ram": f"{random.choice([8, 16, 32, 64])}GB",
                "storage": f"{random.choice([256, 512, 1024, 2048])}GB SSD",
                "battery": f"{random.randint(45, 99)}Wh",
                "graphics": "Integrated" if price < 70000 else f"RTX {random.choice([3050, 4050, 4060, 4070, 4080, 4090])}",
                "os": "macOS" if brand == "Apple" else "Windows 11",
                "weight": f"{random.uniform(0.9, 3.2):.2f}kg"
            }
        })

    with open("huge_dataset.json", "w") as f:
        json.dump(devices, f, indent=2)
    print("Generated huge_dataset.json with 100 devices.")

if __name__ == "__main__":
    generate()
