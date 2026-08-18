import torch
import torch.nn as nn
import numpy as np

class KnowledgeGuidedFusion(nn.Module):
    """
    Core novelty: Gated fusion of XGBoost and FT-Transformer features
    biased by agricultural knowledge matrix.
    """
    def __init__(self, dim_xgb=128, dim_ft=64, num_crops=22, num_features=7, knowledge_matrix=None):
        super().__init__()
        self.dim_total = dim_xgb + dim_ft
        
        # Gated network: decides how much to trust each branch
        self.gate = nn.Sequential(
            nn.Linear(self.dim_total, 128),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(128, self.dim_total),
            nn.Sigmoid()
        )
        
        # Knowledge Matrix as learnable parameter
        if knowledge_matrix is not None:
            init_tensor = torch.tensor(knowledge_matrix, dtype=torch.float32)
        else:
            init_tensor = torch.randn(num_crops, num_features) * 0.1
        
        self.knowledge_matrix = nn.Parameter(init_tensor, requires_grad=True)
        
        # Projects flattened knowledge to bias vector
        self.knowledge_proj = nn.Linear(num_crops * num_features, self.dim_total)
        
        # Layer norm for stability
        self.layer_norm = nn.LayerNorm(self.dim_total)
    
    def forward(self, f_xgb, f_ft):
        """
        Args:
            f_xgb: (batch, dim_xgb) - XGBoost decision features
            f_ft: (batch, dim_ft) - FT-Transformer context features
        Returns:
            f_fused: (batch, dim_total) - Fused representation
            gate: (batch, dim_total) - Gate values for analysis
        """
        # Concatenate
        concat = torch.cat([f_xgb, f_ft], dim=1)  # (batch, dim_total)
        
        # 1. Compute adaptive gate
        gate = self.gate(concat)  # (batch, dim_total)
        
        # 2. Compute knowledge bias
        K_flat = self.knowledge_matrix.view(-1)  # (num_crops * num_features,)
        k_bias = self.knowledge_proj(K_flat.unsqueeze(0))  # (1, dim_total)
        
        # 3. Fused representation:
        #    - gate * concat: Trust the concatenated features
        #    - (1-gate) * concat.detach(): Force gate to learn (stop gradient)
        #    - 0.1 * k_bias: Add knowledge prior (scaled)
        f_fused = gate * concat + (1 - gate) * concat.detach() + 0.1 * k_bias
        
        # Layer norm for stability
        f_fused = self.layer_norm(f_fused)
        
        return f_fused, gate
