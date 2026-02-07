# MLX Python tutorial run LLM locally on Mac pip install mlx-lm generate text fine tune quantize model 2025

> Generated 2026-02-07T00:21:25.400242+00:00

# Running Large Language Models Locally on Mac with MLX

This guide provides a comprehensive walkthrough on utilizing the `mlx-lm` Python package to run large language models (LLMs) locally on Mac systems equipped with Apple Silicon. We'll cover installation, text generation, fine-tuning, and model quantization.

## Prerequisites

- **Hardware**: Apple Silicon Mac (e.g., M1, M2, M3).
- **Operating System**: macOS 15.0 or higher.
- **Python**: Version 3.10 or later.

## Installation

To install the `mlx-lm` package, you can use either `pip` or `conda`:

- **Using pip**:

  ```bash
  pip install mlx-lm
  ```

- **Using conda**:

  ```bash
  conda install -c conda-forge mlx-lm
  ```

This package integrates seamlessly with the Hugging Face Hub, allowing access to a vast array of pre-trained LLMs. ([github.com](https://github.com/ml-explore/mlx-lm?utm_source=openai))

## Generating Text

Once installed, you can generate text using the command-line interface or the Python API.

### Command-Line Interface

To generate text directly from the terminal:

```bash
mlx_lm.generate --prompt "How tall is Mt Everest?"
```

This command downloads the default model and generates a response to the provided prompt. To explore additional options, use:

```bash
mlx_lm.generate --help
```

### Python API

For more control, you can use the Python API:

```python
from mlx_lm import load, generate

# Load the model and tokenizer
model, tokenizer = load("mlx-community/Mistral-7B-Instruct-v0.3-4bit")

# Define the prompt
prompt = "Write a story about Einstein"

# Generate text
response = generate(model, tokenizer, prompt=prompt, verbose=True)
print(response)
```

This script loads a specified model and generates text based on the given prompt. ([github.com](https://github.com/ml-explore/mlx-lm?utm_source=openai))

## Fine-Tuning Models

Fine-tuning allows you to adapt a pre-trained model to specific tasks or datasets. `mlx-lm` supports both low-rank adaptation (LoRA) and full model fine-tuning.

### Steps for Fine-Tuning

1. **Prepare Your Dataset**: Ensure your dataset is in a compatible format.

2. **Fine-Tune the Model**:

   ```bash
   mlx_lm.fine_tune --model <model_name> --data <dataset_path> --output <output_dir>
   ```

   Replace `<model_name>` with the desired model, `<dataset_path>` with your dataset location, and `<output_dir>` with the directory to save the fine-tuned model.

3. **Evaluate the Fine-Tuned Model**: After fine-tuning, assess the model's performance on a validation set to ensure it meets your requirements.

For detailed configurations and options, refer to the `mlx-lm` documentation. ([github.com](https://github.com/ml-explore/mlx-lm?utm_source=openai))

## Quantizing Models

Quantization reduces the model's size and can improve inference speed, making it more efficient for deployment on resource-constrained devices.

### Quantization Process

1. **Quantize the Model**:

   ```bash
   mlx_lm.convert --model <model_name> -q --output <output_dir>
   ```

   The `-q` flag enables quantization. Replace `<model_name>` with the model you wish to quantize and `<output_dir>` with the directory to save the quantized model.

2. **Use the Quantized Model**: Load and use the quantized model as you would with any other model in `mlx-lm`.

Quantized models are particularly useful for deploying LLMs on devices with limited computational resources. ([github.com](https://github.com/ml-explore/mlx-lm?utm_source=openai))

## Additional Resources

- **MLX-LM GitHub Repository**: Contains source code, examples, and further documentation. ([github.com](https://github.com/ml-explore/mlx-lm?utm_source=openai))

- **Hugging Face MLX Community**: Offers a collection of MLX-compatible models ready for use.

By following this guide, you can effectively run, fine-tune, and optimize large language models locally on your Mac using the `mlx-lm` package. 

---

## Sources

1. [GitHub - ml-explore/mlx-lm: Run LLMs with MLX](https://github.com/ml-explore/mlx-lm?utm_source=openai)
