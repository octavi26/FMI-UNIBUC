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

class SEBlock(nn.Module):
    def __init__(self, channel, reduction=16):
        super(SEBlock, self).__init__()
        self.avg_pool = nn.AdaptiveAvgPool1d(1)
        self.fc = nn.Sequential(
            nn.Linear(channel, channel // reduction, bias=False),
            nn.ReLU(inplace=True),
            nn.Linear(channel // reduction, channel, bias=False),
            nn.Sigmoid()
        )
    def forward(self, x):
        b, c, _ = x.size()
        y = self.avg_pool(x).view(b, c)
        y = self.fc(y).view(b, c, 1)
        return x * y.expand_as(x)

class V7Net(nn.Module):
    """
    V7 DeepPulse Attention: Added Squeeze-and-Excitation (SE) + Deeper Dense Layers
    """
    def __init__(self):
        super(V7Net, self).__init__()
        self.gamma = nn.Parameter(torch.ones(1) * 0.5)
        
        self.stem2d = nn.Sequential(
            nn.Conv2d(1, 128, kernel_size=(11, 1), padding=(5, 0), bias=False),
            nn.InstanceNorm2d(128), nn.GELU(),
            nn.Conv2d(128, 128, kernel_size=(1, 3), padding=(0, 1), bias=False),
            nn.InstanceNorm2d(128), nn.GELU(),
            nn.MaxPool2d(kernel_size=(1, 2))
        )
        
        self.v_attn = nn.Sequential(
            nn.Linear(27, 128), nn.GELU(),
            nn.Linear(128, 1), nn.Sigmoid()
        )
        
        self.dense_init = nn.Conv1d(128, 256, kernel_size=3, padding=1)
        self.block1 = Dense1DBlock(256, 128); self.se1 = SEBlock(384)
        self.block2 = Dense1DBlock(384, 128); self.se2 = SEBlock(512)
        self.block3 = Dense1DBlock(512, 128); self.se3 = SEBlock(640)
        self.block4 = Dense1DBlock(640, 128); self.se4 = SEBlock(768)
        self.block5 = Dense1DBlock(768, 128); self.se5 = SEBlock(896)
        self.block6 = Dense1DBlock(896, 128); self.se6 = SEBlock(1024)
        
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.shared = nn.Linear(1024, 256)
        self.ordinal_head = nn.Linear(256, 4) 
        self.regress_head = nn.Linear(256, 1)

    def forward(self, x):
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma))
        x = self.stem2d(x)
        attn = self.v_attn(x).squeeze(-1)
        x = torch.mean(x, dim=-1) * attn
        x = self.dense_init(x)
        x = self.block1(x); x = self.se1(x)
        x = self.block2(x); x = self.se2(x)
        x = self.block3(x); x = self.se3(x)
        x = self.block4(x); x = self.se4(x)
        x = self.block5(x); x = self.se5(x)
        x = self.block6(x); x = self.se6(x)
        x = self.avgpool(x).squeeze(-1)
        x = F.gelu(self.shared(x))
        return self.ordinal_head(x), self.regress_head(x)
