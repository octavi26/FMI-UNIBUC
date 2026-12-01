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
        # Adjust identity if channels changed (though in this specific loop they grow)
        if identity.shape[1] != out.shape[1]:
            return out # simpler for this counting dense loop
        return out + identity

class V8Net(nn.Module):
    '''
    V8 DeepPulse RNN: Multi-Scale Vertical Stem + Bi-GRU Counter
    '''
    def __init__(self, d_model=128):
        super(V8Net, self).__init__()
        self.gamma = nn.Parameter(torch.ones(1) * 0.5)
        
        # Multi-Scale Vertical Stem
        self.branch1 = nn.Conv2d(1, 32, kernel_size=(3, 1), padding=(1, 0), bias=False)
        self.branch2 = nn.Conv2d(1, 32, kernel_size=(7, 1), padding=(3, 0), bias=False)
        self.branch3 = nn.Conv2d(1, 32, kernel_size=(11, 1), padding=(5, 0), bias=False)
        self.branch4 = nn.Conv2d(1, 32, kernel_size=(15, 1), padding=(7, 0), bias=False)
        
        self.stem_bn = nn.InstanceNorm2d(128)
        self.stem_conv = nn.Conv2d(128, d_model, kernel_size=(1, 3), padding=(0, 1), bias=False)
        self.pool = nn.MaxPool2d(kernel_size=(1, 2))
        
        # Sequence Modeling
        self.width_pool = nn.AdaptiveAvgPool2d((128, 1))
        
        # Bi-Directional GRU to count pulses across the 128 slices
        self.rnn = nn.GRU(d_model, 128, num_layers=2, bidirectional=True, batch_first=True, dropout=0.2)
        
        # Dense blocks on RNN output
        self.dense_init = nn.Conv1d(256, 256, kernel_size=3, padding=1)
        self.block1 = ResNeXtBlock(256, 256)
        self.block2 = ResNeXtBlock(256, 256)
        
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.shared = nn.Linear(256, 256)
        self.ordinal_head = nn.Linear(256, 4) 
        self.regress_head = nn.Linear(256, 1)

    def forward(self, x):
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma))
        
        # Multi-scale Stem
        x1 = self.branch1(x); x2 = self.branch2(x); x3 = self.branch3(x); x4 = self.branch4(x)
        x = torch.cat([x1, x2, x3, x4], dim=1)
        x = F.gelu(self.stem_bn(x))
        x = self.pool(F.gelu(self.stem_conv(x)))
        
        # Collapse to sequence
        x = self.width_pool(x).squeeze(-1).permute(0, 2, 1) # (B, 128, d_model)
        
        # RNN sequence processing
        x, _ = self.rnn(x) # (B, 128, 256)
        x = x.permute(0, 2, 1) # (B, 256, 128)
        
        # Final refinement
        x = self.dense_init(x)
        x = self.block1(x)
        x = self.block2(x)
        
        x = self.avgpool(x).squeeze(-1)
        x = F.gelu(self.shared(x))
        return self.ordinal_head(x), self.regress_head(x)
