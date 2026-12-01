import torch
import torch.nn as nn
import torch.nn.functional as F

class Dense1DBlock(nn.Module):
    def __init__(self, in_channels, growth_rate=64):
        super(Dense1DBlock, self).__init__()
        self.bn = nn.InstanceNorm1d(in_channels)
        self.conv = nn.Conv1d(in_channels, growth_rate, kernel_size=3, padding=1, bias=False)
    def forward(self, x):
        out = self.conv(F.gelu(self.bn(x)))
        return torch.cat([x, out], 1)

class HorizonNet(nn.Module):
    def __init__(self, num_classes=5):
        super(HorizonNet, self).__init__()
        self.gamma = nn.Parameter(torch.ones(1) * 0.5)
        self.stem = nn.Sequential(
            nn.Conv2d(1, 64, kernel_size=(3, 11), padding=(1, 5), bias=False),
            nn.InstanceNorm2d(64), nn.GELU(),
            nn.Conv2d(64, 128, kernel_size=(3, 7), padding=(1, 3), bias=False),
            nn.InstanceNorm2d(128), nn.GELU(),
            nn.MaxPool2d(kernel_size=(1, 2))
        )
        self.width_pool = nn.AdaptiveAvgPool2d((128, 1))
        self.backbone_init = nn.Conv1d(128, 128, kernel_size=3, padding=1)
        self.block1 = Dense1DBlock(128, 64)
        self.block2 = Dense1DBlock(192, 64)
        self.block3 = Dense1DBlock(256, 64)
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.shared = nn.Linear(320, 128)
        self.ordinal_head = nn.Linear(128, 4) 

    def forward(self, x):
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma))
        x = self.stem(x)
        x = self.width_pool(x).squeeze(-1)
        x = self.backbone_init(x)
        x = self.block1(x)
        x = self.block2(x)
        x = self.block3(x)
        x = self.avgpool(x).squeeze(-1)
        x = F.gelu(self.shared(x))
        return self.ordinal_head(x)
