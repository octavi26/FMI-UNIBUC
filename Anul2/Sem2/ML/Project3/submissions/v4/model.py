import torch
import torch.nn as nn
import torch.nn.functional as F

class MultiScaleStem(nn.Module):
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

class TransCounterNet(nn.Module):
    """
    V4: Transformer-based counting. 
    Processes the 128 frequency rows as a sequence to count horizontal lines.
    """
    def __init__(self, d_model=128, nhead=8, num_layers=4):
        super(TransCounterNet, self).__init__()
        
        self.gamma = nn.Parameter(torch.ones(1) * 0.5)
        
        # Stem: Extract horizontal features
        self.stem1 = MultiScaleStem(1, 64)
        self.pool1 = nn.MaxPool2d(kernel_size=(1, 2))
        self.stem2 = MultiScaleStem(64, d_model)
        
        # Horizontal Collapse -> Sequence of 128 (height)
        self.width_pool = nn.AdaptiveAvgPool2d((128, 1))
        
        # Positional Encoding for the 128 frequency bins
        self.pos_embedding = nn.Parameter(torch.randn(1, 128, d_model))
        
        # Transformer Encoder to "see" and "count" lines across the sequence
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model, 
            nhead=nhead, 
            dim_feedforward=512, 
            dropout=0.1, 
            activation='gelu',
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.shared = nn.Linear(d_model, 128)
        self.ordinal_head = nn.Linear(128, 4) 
        self.regress_head = nn.Linear(128, 1)

    def forward(self, x):
        # Learnable Gamma
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma))
        
        x = self.stem1(x)
        x = self.pool1(x)
        x = self.stem2(x)
        
        # Collapse width -> Sequence (B, C, H) -> (B, H, C)
        x = self.width_pool(x).squeeze(-1).permute(0, 2, 1)
        
        # Add Positional Info
        x = x + self.pos_embedding
        
        # Attend to lines across all frequencies
        x = self.transformer(x)
        
        # Aggregate and Predict
        x = x.permute(0, 2, 1) # back to (B, C, H)
        x = self.avgpool(x).squeeze(-1)
        x = F.gelu(self.shared(x))
        
        return self.ordinal_head(x), self.regress_head(x)
