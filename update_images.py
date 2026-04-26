import json
import os

file_path = 'huge_dataset.json'
with open(file_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

m_ids = [
    '1511707171634-5f897ff02aa9',
    '1598327105666-5b89351aff97',
    '1523206489230-c012c64b2b48',
    '1512941937669-90a1b58e7e9c',
    '1533228894193-49033626245d'
]
l_ids = [
    '1496181133206-80ce9b88a853',
    '1486312338219-ce68d2c6f44d',
    '1588872657578-7efd1f1555ed',
    '1525547718571-014ad7323169',
    '1603302576837-37561b2e2302'
]

for i, d in enumerate(data):
    cat = d.get('category', 'mobile')
    if cat == 'laptop':
        img_id = l_ids[i % len(l_ids)]
    else:
        img_id = m_ids[i % len(m_ids)]
    d['image_url'] = f"https://images.unsplash.com/photo-{img_id}?w=400&h=600&fit=crop"

with open(file_path, 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2)

print(f"Successfully updated {len(data)} items with Unsplash images.")
