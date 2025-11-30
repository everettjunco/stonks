# modeling/models/lstm_model.py
import logging
import os
import numpy as np
from tensorflow.keras.models import Sequential, save_model, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout
from modeling.model_registry import register_model
from modeling.models.base_model import BaseModel

logger = logging.getLogger(__name__)

@register_model("lstm")
class LSTMModel(BaseModel):
    def __init__(self, config, logger=None, **hyperparams):
        super().__init__(config, logger, **hyperparams)
        self.model = None

    def _validate_and_reshape_input(self, X, context="fit"):
        """
        Validate and reshape input data for LSTM.
        
        LSTM requires 3D input: (samples, timesteps, features)
        If 2D input provided: (samples, features), reshape to (samples, features, 1)
        
        Parameters
        ----------
        X : np.ndarray
            Input data
        context : str
            Context for error messages ("fit" or "predict")
        
        Returns
        -------
        np.ndarray
            Reshaped 3D array
        """
        import numpy as np
        
        if X.ndim == 1:
            raise ValueError(
                f"LSTM {context}: Expected 2D or 3D input, got 1D array with shape {X.shape}. "
                "Please reshape your data to (samples, features) or (samples, timesteps, features)."
            )
        
        if X.ndim == 2:
            # Reshape 2D to 3D: (samples, features) -> (samples, features, 1)
            # This treats each feature as a timestep with 1 feature
            self.logger.debug(f"Auto-reshaping 2D input {X.shape} to 3D for LSTM")
            X = X.reshape(X.shape[0], X.shape[1], 1)
            self.logger.debug(f"Reshaped to {X.shape}")
        
        if X.ndim == 3:
            return X
        
        if X.ndim > 3:
            raise ValueError(
                f"LSTM {context}: Expected 2D or 3D input, got {X.ndim}D array with shape {X.shape}. "
                "LSTM only supports (samples, features) or (samples, timesteps, features)."
            )
        
        return X

    def fit(self, X, y):
        import numpy as np
        
        # Validate and reshape input
        X = self._validate_and_reshape_input(X, context="fit")
        
        epochs = self.hyperparams.get("epochs", 20)
        units = self.hyperparams.get("units", 100)
        dropout = self.hyperparams.get("dropout", 0.2)
        batch_size = self.hyperparams.get("batch_size", 32)

        self.logger.debug(f"Building LSTM model with units={units}, dropout={dropout}")

        # X is now guaranteed to be 3D
        input_shape = (X.shape[1], X.shape[2])

        self.model = Sequential()
        self.model.add(LSTM(units=units, input_shape=input_shape))
        self.model.add(Dropout(dropout))
        self.model.add(Dense(y.shape[1] if y.ndim>1 else 1))

        self.model.compile(optimizer='adam', loss='mse')

        self.logger.debug("Training LSTM model.")
        self.model.fit(X, y, epochs=epochs, batch_size=batch_size, verbose=1 if self.config["app"].get("DEBUG") else 0)

    def predict(self, X):
        # Validate and reshape input (same as fit)
        X = self._validate_and_reshape_input(X, context="predict")
        return self.model.predict(X)

    def save(self, path):
        self.logger.debug(f"Saving LSTM model to {path}")
        # Use native Keras format (.keras) instead of HDF5
        if not path.endswith('.keras'):
            path = path.rsplit('.', 1)[0] + '.keras' if '.' in path else path + '.keras'
        save_model(self.model, path)

    def load(self, path):
        self.logger.debug(f"Loading LSTM model from {path}")
        # Check for both .keras and .h5 formats
        if not path.endswith(('.keras', '.h5')):
            # Try .keras first
            keras_path = path + '.keras'
            h5_path = path + '.h5'
            if os.path.exists(keras_path):
                path = keras_path
            elif os.path.exists(h5_path):
                path = h5_path
            else:
                path = keras_path  # Will fail with clear error
        
        self.model = load_model(path)

    def get_capabilities(self):
        return {
            "requires_sequences": True,
            "requires_scaling": True,
            "requires_stationarity": False,
            "supports_multistep": True
        }

