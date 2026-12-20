@echo off
cd C:\Users\parks\lerobot
.venv\Scripts\lerobot-train ^
  --policy.type=act ^
  --dataset.repo_id=local/robot_arm ^
  --dataset.root=C:/Users/parks/esp32_robot_arm/new_lerobot_dataset ^
  --output_dir=C:/Users/parks/esp32_robot_arm/newtrain_output ^
  --batch_size=8 ^
  --steps=100000 ^
  --eval_freq=0 ^
  --wandb.enable=false ^
  --policy.push_to_hub=false
