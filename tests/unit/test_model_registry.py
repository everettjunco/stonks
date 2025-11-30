"""
Unit tests for model registry.
"""
import pytest
from modeling.model_registry import MODEL_REGISTRY, register_model, get_model_class


@pytest.mark.unit
class TestModelRegistry:
    """Test suite for model registry functionality."""
    
    def test_models_are_registered(self):
        """Test that models are automatically registered on import."""
        # Import models module which should trigger registration
        import modeling.models
        
        assert len(MODEL_REGISTRY) > 0, "No models registered in MODEL_REGISTRY"
    
    def test_expected_models_registered(self):
        """Test that expected models are registered."""
        import modeling.models
        
        expected_models = ['lstm', 'rf', 'arima']
        for model_name in expected_models:
            assert model_name in MODEL_REGISTRY, f"Expected model '{model_name}' not registered"
    
    def test_get_model_class_returns_class(self):
        """Test that get_model_class returns a valid class."""
        import modeling.models
        
        model_class = get_model_class('rf')
        assert model_class is not None
        assert hasattr(model_class, '__init__')
        assert hasattr(model_class, 'fit')
        assert hasattr(model_class, 'predict')
    
    def test_get_model_class_raises_for_unknown_model(self):
        """Test that get_model_class raises KeyError for unknown model."""
        with pytest.raises(KeyError, match="not found in registry"):
            get_model_class('nonexistent_model')
    
    def test_register_model_decorator(self):
        """Test that register_model decorator works correctly."""
        from modeling.models.base_model import BaseModel
        
        @register_model("test_model")
        class TestModel(BaseModel):
            def fit(self, X, y):
                pass
            
            def predict(self, X):
                return X
            
            def save(self, path):
                pass
            
            def load(self, path):
                pass
        
        assert "test_model" in MODEL_REGISTRY
        assert MODEL_REGISTRY["test_model"] == TestModel
    
    def test_model_classes_have_required_methods(self):
        """Test that all registered models have required methods."""
        import modeling.models
        
        required_methods = ['fit', 'predict', 'save', 'load']
        
        for model_name, model_class in MODEL_REGISTRY.items():
            for method in required_methods:
                assert hasattr(model_class, method), \
                    f"Model '{model_name}' missing required method: {method}"
    
    def test_model_instantiation(self, sample_config):
        """Test that registered models can be instantiated."""
        import modeling.models
        
        for model_name in ['rf', 'lstm', 'arima']:
            model_class = get_model_class(model_name)
            
            # Get default hyperparams from config
            models_config = sample_config['models']
            model_config = next(
                (m for m in models_config['AVAILABLE_MODELS'] if m['name'] == model_name),
                {'default_hyperparams': {}}
            )
            
            # Instantiate model
            model = model_class(
                config=sample_config,
                logger=None,
                **model_config.get('default_hyperparams', {})
            )
            
            assert model is not None
            assert hasattr(model, 'config')
            assert hasattr(model, 'hyperparams')

