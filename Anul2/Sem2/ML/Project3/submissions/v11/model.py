import torch
import torch.nn as nn
import torch.nn.functional as F

class ResNeXtBlock(nn.Module):
    def __init__(self, in_channels, growth_rate=128, cardinality=32):
        super(ResNeXtBlock, self).__init__()
        self.bn1 = nn.InstanceNorm1d(in_channels)
        self.conv1 = nn.Conv1d(in_channels, growth_rate, kernel_size=3, padding=1, groups=cardinality, bias=False)
        self.bn2 = nn.InstanceNorm1d(growth_rate)
        self.conv2 = nn.Conv1d(growth_rate, growth_rate, kernel_size=3, padding=1, groups=cardinality, bias=False)
    def forward(self, x):
        identity = x
        out = self.conv1(F.gelu(self.bn1(x)))
        out = self.conv2(F.gelu(self.bn2(out)))
        if identity.shape[1] != out.shape[1]: return out
        return out + identity

class VerticalTower(nn.Module):
    def __init__(self, k_size, d_model):
        super().__init__()
        self.stem = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=(k_size, 1), padding=(k_size//2, 0), bias=False),
            nn.InstanceNorm2d(32), nn.GELU(),
            nn.Conv2d(32, 64, kernel_size=(1, 3), padding=(0, 1), bias=False),
            nn.InstanceNorm2d(64), nn.GELU()
        )
        self.pool = nn.AdaptiveAvgPool2d((128, 1))
        self.rnn = nn.GRU(64, d_model//2, num_layers=1, bidirectional=True, batch_first=True)
    def forward(self, x):
        x = self.stem(x)
        x = self.pool(x).squeeze(-1).permute(0, 2, 1)
        x, _ = self.rnn(x)
        return x # (B, 128, d_model)

class V11Net(nn.Module):
    """
    V11 Multi-Tower: Three parallel paths for different streak scales
    """
    def __init__(self, d_model=128):
        super(V11Net, self).__init__()
        self.gamma = nn.Parameter(torch.ones(1) * 0.5)
        
        self.tower1 = VerticalTower(3, d_model)
        self.tower2 = VerticalTower(7, d_model)
        self.tower3 = VerticalTower(15, d_model)
        
        # Merge Towers
        self.dense_init = nn.Conv1d(d_model * 3, 256, kernel_size=3, padding=1)
        self.block1 = ResNeXtBlock(256, 256)
        self.block2 = ResNeXtBlock(256, 256)
        self.block3 = ResNeXtBlock(256, 256)
        
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.dropout = nn.Dropout(0.4)
        self.shared = nn.Linear(256, 256)
        
        self.ordinal_head = nn.Linear(256, 4) 
        self.regress_head = nn.Linear(256, 1)

    def forward(self, x):
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma))
        
        t1 = self.tower1(x)
        t2 = self.tower2(x)
        t3 = self.tower3(x)
        
        x = torch.cat([t1, t2, t3], dim=-1).permute(0, 2, 1) # (B, 3*d_model, 128)
        
        x = self.dense_init(x)
        x = self.block1(x)
        x = self.block2(x)
        x = self.block3(x)
        
        x = self.avgpool(x).squeeze(-1)
        x = self.dropout(F.gelu(self.shared(x)))
        return self.ordinal_head(x), self.regress_head(x)
