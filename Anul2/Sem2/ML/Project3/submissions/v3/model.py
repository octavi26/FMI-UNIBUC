import torch
import torch.nn as nn
import torch.nn.functional as F

class MultiScaleStem(nn.Module):
    """
    Multi-Scale Stem for catching horizontal lines, vertical spikes, and general context.
    """
    def __init__(self, in_channels, out_channels):
        super().__init__()
        c = out_channels // 4
        self.branch_h = nn.Conv2d(in_channels, c, kernel_size=(1, 15), padding=(0, 7), bias=False)
        self.branch_v = nn.Conv2d(in_channels, c, kernel_size=(15, 1), padding=(7, 0), bias=False)
        self.branch_c = nn.Conv2d(in_channels, c, kernel_size=(3, 3), padding=(1, 1), bias=False)
        self.branch_p = nn.Conv2d(in_channels, c, kernel_size=(7, 7), padding=(3, 3), bias=False)
        self.bn = nn.InstanceNorm2d(out_channels)
        
    def forward(self, x):
        h = self.branch_h(x)
        v = self.branch_v(x)
        c = self.branch_c(x)
        p = self.branch_p(x)
        out = torch.cat([h, v, c, p], dim=1)
        return F.gelu(self.bn(out))

class Dense1DBlock(nn.Module):
    def __init__(self, in_channels, growth_rate=64):
        super(Dense1DBlock, self).__init__()
        self.bn = nn.InstanceNorm1d(in_channels)
        self.conv = nn.Conv1d(in_channels, growth_rate, kernel_size=3, padding=1, bias=False)
    
    def forward(self, x):
        out = self.conv(F.gelu(self.bn(x)))
        return torch.cat([x, out], 1)

class V3Net(nn.Module):
    """
    V3Net: Multi-Scale Stem + 1D Dense Backbone + Dual Head (Ordinal & Regression)
    """
    def __init__(self, num_classes=5):
        super(V3Net, self).__init__()
        
        self.gamma = nn.Parameter(torch.ones(1) * 0.5)
        
        self.stem1 = MultiScaleStem(1, 64)
        self.pool1 = nn.MaxPool2d(kernel_size=(1, 2))
        self.stem2 = MultiScaleStem(64, 128)
        self.width_pool = nn.AdaptiveAvgPool2d((128, 1))
        
        self.backbone_init = nn.Conv1d(128, 128, kernel_size=3, padding=1)
        self.block1 = Dense1DBlock(128, 64)
        self.block2 = Dense1DBlock(192, 64)
        self.block3 = Dense1DBlock(256, 64)
        self.block4 = Dense1DBlock(320, 64) # Added extra depth
        
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        
        self.shared = nn.Linear(384, 128)
        self.ordinal_head = nn.Linear(128, 4) 
        self.regress_head = nn.Linear(128, 1)

    def forward(self, x):
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma))
        
        x = self.stem1(x)
        x = self.pool1(x)
        x = self.stem2(x)
        x = self.width_pool(x).squeeze(-1)
        
        x = self.backbone_init(x)
        x = self.block1(x)
        x = self.block2(x)
        x = self.block3(x)
        x = self.block4(x)
        
        x = self.avgpool(x).squeeze(-1)
        x = F.gelu(self.shared(x))
        
        return self.ordinal_head(x), self.regress_head(x)
