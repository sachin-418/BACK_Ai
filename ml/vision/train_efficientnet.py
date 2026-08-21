"""
EfficientNet-B0 transfer learning for skin lesion classification.

Why this file exists:
    EfficientNet-B0 provides best accuracy/parameter ratio for HAM10000.
    Transfer learning from ImageNet, fine-tuned on dermatology images.

Input: data/processed/ham10000/ (224x224 images)
Output: artifacts/image_model/ (SavedModel + label encoder)
"""
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import models, transforms
from pathlib import Path
import json

ROOT = Path(__file__).parent.parent.parent
ARTIFACTS = ROOT / "artifacts" / "image_model"


def create_model(num_classes=7):
    """Create EfficientNet-B0 with custom classifier."""
    model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
    for param in model.parameters():
        param.requires_grad = False
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(in_features, num_classes)
    )
    return model


def get_transforms():
    """Image preprocessing transforms."""
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(),
        transforms.RandomRotation(20),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    return train_transform, val_transform


if __name__ == "__main__":
    print("EfficientNet-B0 model architecture created.")
    model = create_model(num_classes=7)
    print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")
    print(f"Trainable: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")
