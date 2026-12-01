import torch
import torch.nn as nn
import torch.nn.functional as F

class Dense1DBlock(nn.Module):
    def __init__(self, in_channels, growth_rate=128):
        super(Dense1DBlock, self).__init__()
        self.bn1 = nn.InstanceNorm1d(in_channels)
        self.conv1 = nn.Conv1d(in_channels, growth_rate, kernel_size=3, padding=1, bias=False)
        self.bn2 = nn.InstanceNorm1d(growth_rate)
        self.conv2 = nn.Conv1d(growth_rate, growth_rate, kernel_size=3, padding=1, bias=False)
    def forward(self, x):
        out = self.conv1(F.gelu(self.bn1(x)))
        out = self.conv2(F.gelu(self.bn2(out)))
        return torch.cat([x, out], 1)

class V6Net(nn.Module):
    """
    V6 DeepPulse Plus: Larger Kernels + Deeper Backbone + Mixup-Ready
    """
    def __init__(self):
        super(V6Net, self).__init__()
        self.gamma = nn.Parameter(torch.ones(1) * 0.5)
        
        # Larger vertical kernel (11,1) for better streak tracing
        self.stem2d = nn.Sequential(
            nn.Conv2d(1, 128, kernel_size=(11, 1), padding=(5, 0), bias=False),
            nn.InstanceNorm2d(128), nn.GELU(),
            nn.Conv2d(128, 128, kernel_size=(1, 3), padding=(0, 1), bias=False),
            nn.InstanceNorm2d(128), nn.GELU(),
            nn.MaxPool2d(kernel_size=(1, 2))
        )
        
        # Enhanced Attention
        self.v_attn = nn.Sequential(
            nn.Linear(27, 128), nn.GELU(),
            nn.Linear(128, 1), nn.Sigmoid()
        )
        
        # Massive 1D Backbone (Growth Rate 128, 5 Blocks)
        self.dense_init = nn.Conv1d(128, 256, kernel_size=3, padding=1)
        self.block1 = Dense1DBlock(256, 128)
        self.block2 = Dense1DBlock(384, 128)
        self.block3 = Dense1DBlock(512, 128)
        self.block4 = Dense1DBlock(640, 128)
        self.block5 = Dense1DBlock(768, 128)
        
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.shared = nn.Linear(896, 256)
        
        self.ordinal_head = nn.Linear(256, 4) 
        self.regress_head = nn.Linear(256, 1)

    def forward(self, x):
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma))
        x = self.stem2d(x)
        attn = self.v_attn(x).squeeze(-1)
        x = torch.mean(x, dim=-1) * attn
        x = self.dense_init(x)
        x = self.block1(x); x = self.block2(x); x = self.block3(x); x = self.block4(x); x = self.block5(x)
        x = self.avgpool(x).squeeze(-1)
        x = F.gelu(self.shared(x))
        return self.ordinal_head(x), self.regress_head(x)
