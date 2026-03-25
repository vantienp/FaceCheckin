import os
import onnxruntime as ort
import numpy as np
from typing import List, Dict, Union
from app.core.exceptions import ModelLoadError

class OnnxModel:
    """
    Generic wrapper for ONNX models to manage session, providers, and inference.
    Designed for Raspberry Pi and generic CPU/GPU environments.
    """
    def __init__(self, model_path: str, num_threads: int = 4, providers: List[str] = None):
        """
        Initialize ONNX session.
        :param model_path: Path to .onnx file
        :param num_threads: Number of threads for CPU execution
        :param providers: List of ONNX execution providers
        """
        if not os.path.exists(model_path):
            raise ModelLoadError(model_path, "File not found")
            
        self.model_path = model_path
        self.num_threads = num_threads
        
        # Default to CPU provider if none provided, optimized for Raspberry Pi 5
        if providers is None:
            providers = ['CPUExecutionProvider']
            
        try:
            # Configure session options
            sess_opts = ort.SessionOptions()
            sess_opts.intra_op_num_threads = self.num_threads
            sess_opts.inter_op_num_threads = 1  # Optimized for single pipeline flow
            sess_opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
            sess_opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
            
            # Initialize Inference Session
            self.session = ort.InferenceSession(self.model_path, sess_options=sess_opts, providers=providers)
        except Exception as e:
            raise ModelLoadError(self.model_path, str(e))
        
        # Get input and output information
        self.input_nodes = self.session.get_inputs()
        self.output_nodes = self.session.get_outputs()
        
        self.input_names = [node.name for node in self.input_nodes]
        self.output_names = [node.name for node in self.output_nodes]
        
    def run(self, inputs: Dict[str, np.ndarray]) -> List[np.ndarray]:
        """
        Run inference using the provided input dictionary.
        :param inputs: Dictionary of {input_name: numpy_array}
        :return: List of output numpy arrays
        """
        return self.session.run(self.output_names, inputs)
    
    def forward(self, input_blob: np.ndarray) -> List[np.ndarray]:
        """
        Convenience method for models with a single input.
        :param input_blob: Preprocessed input image blob
        :return: List of output numpy arrays
        """
        if len(self.input_names) != 1:
            raise ValueError(f"Model has {len(self.input_names)} inputs. Use .run() instead.")
        return self.run({self.input_names[0]: input_blob})

    def get_input_shape(self, index: int = 0) -> List[Union[int, str, None]]:
        """
        Get input shape for a specific input node.
        """
        return self.input_nodes[index].shape

    def get_output_names(self) -> List[str]:
        """
        Return the list of output node names.
        """
        return self.output_names

    def close(self):
        """Explicitly release the inference session."""
        if hasattr(self, 'session'):
            # Some versions of onnxruntime might not have explicit session cleanup,
            # but deleting the reference helps GC.
            del self.session
            
    def __del__(self):
        self.close()
