"""
流水线封装模块
"""
from .offline_pipeline import OfflinePipeline
from .online_pipeline import OnlinePipeline

__all__ = ["OfflinePipeline", "OnlinePipeline"]
