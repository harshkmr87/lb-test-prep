from typing import Dict, Any
from .base import VoicePipelineBase
from .openai_pipeline import OpenAIPipeline
from .deepgram_elevenlabs_pipeline import DeepgramElevenLabsPipeline
from .openai_realtime_pipeline import OpenAIRealtimePipeline
from src.core.config import settings

class VoicePipelineFactory:
    """Factory for creating voice pipeline instances"""
    
    _pipelines = {
        "openai": OpenAIPipeline,
        "openai_realtime": OpenAIRealtimePipeline,
        "deepgram_elevenlabs": DeepgramElevenLabsPipeline
    }
    
    @classmethod
    def create_pipeline(
        self, 
        pipeline_type: str = None, 
        config: Dict[str, Any] = None
    ) -> VoicePipelineBase:
        """
        Create a voice pipeline instance
        
        Args:
            pipeline_type: Type of pipeline ("openai" or "deepgram_elevenlabs")
            config: Configuration dictionary for the pipeline
            
        Returns:
            Voice pipeline instance
        """
        if pipeline_type is None:
            pipeline_type = settings.VOICE_PIPELINE
        
        if config is None:
            config = {}
        
        if pipeline_type not in self._pipelines:
            raise ValueError(f"Unknown pipeline type: {pipeline_type}")
        
        pipeline_class = self._pipelines[pipeline_type]
        return pipeline_class(config)
    
    @classmethod
    def get_available_pipelines(cls) -> list:
        """Get list of available pipeline types"""
        return list(cls._pipelines.keys())
    
    @classmethod
    def validate_pipeline_config(cls, pipeline_type: str) -> Dict[str, bool]:
        """
        Validate configuration for a specific pipeline type
        
        Args:
            pipeline_type: Type of pipeline to validate
            
        Returns:
            Dict with validation results
        """
        validation = {
            "valid": False,
            "missing_keys": [],
            "errors": []
        }
        
        if pipeline_type == "openai":
            if not settings.OPENAI_API_KEY:
                validation["missing_keys"].append("OPENAI_API_KEY")
            else:
                validation["valid"] = True
                
        elif pipeline_type == "deepgram_elevenlabs":
            missing_keys = []
            if not settings.OPENAI_API_KEY:
                missing_keys.append("OPENAI_API_KEY")
            if not settings.DEEPGRAM_API_KEY:
                missing_keys.append("DEEPGRAM_API_KEY")
            if not settings.ELEVENLABS_API_KEY:
                missing_keys.append("ELEVENLABS_API_KEY")
            if not settings.ELEVENLABS_VOICE_ID:
                missing_keys.append("ELEVENLABS_VOICE_ID")
            
            validation["missing_keys"] = missing_keys
            validation["valid"] = len(missing_keys) == 0
        
        else:
            validation["errors"].append(f"Unknown pipeline type: {pipeline_type}")
        
        return validation

# Global pipeline instance
_pipeline_instance = None

def get_voice_pipeline() -> VoicePipelineBase:
    """Get global voice pipeline instance"""
    global _pipeline_instance
    
    if _pipeline_instance is None:
        _pipeline_instance = VoicePipelineFactory.create_pipeline()
    
    return _pipeline_instance

def set_voice_pipeline(pipeline_type: str, config: Dict[str, Any] = None):
    """Set global voice pipeline instance"""
    global _pipeline_instance
    _pipeline_instance = VoicePipelineFactory.create_pipeline(pipeline_type, config)
