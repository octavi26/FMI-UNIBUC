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

class V10Net(nn.Module):
    """
    V10 Final Search: Refined Bi-GRU + Multi-Scale Stem + Heavy Dropout
    """
    def __init__(self, d_model=256):
        super(V10Net, self).__init__()
        self.gamma = nn.Parameter(torch.ones(1) * 0.5)
        
        # Stem
        self.branch1 = nn.Conv2d(1, 64, kernel_size=(3, 1), padding=(1, 0), bias=False)
        self.branch2 = nn.Conv2d(1, 64, kernel_size=(7, 1), padding=(3, 0), bias=False)
        self.branch3 = nn.Conv2d(1, 64, kernel_size=(11, 1), padding=(5, 0), bias=False)
        self.stem_bn = nn.InstanceNorm2d(192)
        self.stem_conv = nn.Conv2d(192, d_model, kernel_size=(1, 3), padding=(0, 1), bias=False)
        self.pool = nn.MaxPool2d(kernel_size=(1, 2))
        
        self.width_pool = nn.AdaptiveAvgPool2d((128, 1))
        
        # Deep Bi-GRU
        self.rnn = nn.GRU(d_model, 256, num_layers=3, bidirectional=True, batch_first=True, dropout=0.3)
        
        self.dense_init = nn.Conv1d(512, 512, kernel_size=3, padding=1)
        self.block1 = ResNeXtBlock(512, 512)
        self.block2 = ResNeXtBlock(512, 512)
        
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.dropout = nn.Dropout(0.4)
        self.shared = nn.Linear(512, 256)
        
        self.ordinal_head = nn.Linear(256, 4) 
        self.regress_head = nn.Linear(256, 1)

    def forward(self, x):
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma))
        x1 = self.branch1(x); x2 = self.branch2(x); x3 = self.branch3(x)
        x = torch.cat([x1, x2, x3], dim=1); x = F.gelu(self.stem_bn(x))
        x = self.pool(F.gelu(self.stem_conv(x)))
        
        x = self.width_pool(x).squeeze(-1).permute(0, 2, 1)
        x, _ = self.rnn(x)
        x = x.permute(0, 2, 1)
        
        x = self.dense_init(x)
        x = self.block1(x)
        x = self.block2(x)
        
        x = self.avgpool(x).squeeze(-1)
        x = self.dropout(F.gelu(self.shared(x)))
        return self.ordinal_head(x), self.regress_head(x)
