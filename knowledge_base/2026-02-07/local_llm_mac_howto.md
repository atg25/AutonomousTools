# run open source LLM on Mac Apple Silicon locally llama.cpp Ollama MLX homebrew step by step 2025

> Generated 2026-02-07T00:26:23.042972+00:00

# Running Open-Source Large Language Models Locally on Mac with Apple Silicon

This guide provides a comprehensive, step-by-step approach to running open-source Large Language Models (LLMs) on Mac computers equipped with Apple Silicon (M1, M2, M3, etc.) processors. We'll cover the installation and usage of tools like `llama.cpp`, `Ollama`, and `MLX`, utilizing package managers such as Homebrew. The focus is on achieving efficient, local execution of LLMs by 2025.

## Prerequisites

Before proceeding, ensure your system meets the following requirements:

- **Hardware**: Mac with Apple Silicon (M1, M2, M3, etc.).
- **Operating System**: macOS 14.5 (Sonoma) or later.
- **Memory**: Minimum of 16 GB RAM; 32 GB or more is recommended for larger models.
- **Development Tools**: Xcode Command Line Tools.

## Step 1: Install Homebrew

Homebrew is a package manager for macOS that simplifies the installation of software. If you haven't installed it yet:

1. **Open Terminal**.
2. **Install Homebrew** by running:

   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

3. **Verify Installation**:

   ```bash
   brew --version
   ```

   You should see the version number of Homebrew if the installation was successful.

## Step 2: Install Xcode Command Line Tools

Xcode Command Line Tools provide essential compilers and libraries for building software:

1. **Install Xcode Command Line Tools**:

   ```bash
   xcode-select --install
   ```

2. **Verify Installation**:

   ```bash
   xcode-select -p
   ```

   This command should return the path to the developer tools.

## Step 3: Install and Use `llama.cpp`

`llama.cpp` is a C++ implementation optimized for running LLMs efficiently on Apple Silicon.

1. **Clone the Repository**:

   ```bash
   git clone https://github.com/ggerganov/llama.cpp
   cd llama.cpp
   ```

2. **Build with Metal Support**:

   ```bash
   make clean
   LLAMA_METAL=1 make -j$(sysctl -n hw.ncpu)
   ```

   This command compiles `llama.cpp` with Metal support, leveraging Apple's GPU for improved performance.

3. **Download a Model**:

   Choose a model compatible with `llama.cpp`. For instance, to download the Phi-3-mini model:

   ```bash
   curl -L -o models/phi-3-mini.Q4_K_M.gguf https://huggingface.co/TheBloke/phi-3-mini-4k-instruct-GGUF/resolve/main/phi-3-mini.Q4_K_M.gguf
   ```

4. **Run the Model**:

   ```bash
   ./main -m models/phi-3-mini.Q4_K_M.gguf -p "What is the capital of France?" -n 128 -t 4 --no-mmap --mlock --temp 0.7 --top_p 0.9
   ```

   - `-m`: Specifies the model file.
   - `-p`: Prompt text.
   - `-n`: Number of tokens to generate.
   - `-t`: Number of threads to use.
   - `--no-mmap`: Disables memory-mapped file loading.
   - `--mlock`: Locks the model in memory to prevent swapping.
   - `--temp` and `--top_p`: Sampling parameters for text generation.

   This setup ensures efficient execution without overheating or throttling. ([alibaba.com](https://www.alibaba.com/product-insights/how-to-run-open-source-llms-locally-on-a-macbook-air-without-overheating-or-throttling.html?utm_source=openai))

## Step 4: Install and Use `Ollama`

`Ollama` provides a user-friendly interface for running LLMs locally, built on top of `llama.cpp`.

1. **Install Ollama**:

   ```bash
   brew install ollama
   ```

2. **Start the Ollama Service**:

   ```bash
   ollama serve
   ```

   This command runs Ollama in the background, ready to process requests.

3. **Download and Run a Model**:

   ```bash
   ollama run llama3.2
   ```

   - This command downloads and runs the Llama 3.2 model.
   - For larger models, ensure your system has sufficient memory. For example, running a 70B model requires at least 64 GB of RAM. ([qiita.com](https://qiita.com/GeneLab_999/items/a1c92a4669a6b9acec07?utm_source=openai))

4. **Configure Ollama for Optimal Performance**:

   Create a configuration file at `~/.ollama/config.json` with the following content:

   ```json
   {
     "num_ctx": 4096,
     "num_gpu": 48,
     "num_thread": 6,
     "no_mul_mat_q": false
   }
   ```

   - `num_ctx`: Context length.
   - `num_gpu`: Number of layers offloaded to the GPU.
   - `num_thread`: Number of CPU threads to use.
   - `no_mul_mat_q`: Enables Metal-accelerated matrix multiplication.

   This configuration optimizes Ollama's performance on Apple Silicon. ([alibaba.com](https://www.alibaba.com/product-insights/how-to-run-a-local-llm-on-your-mac-without-melting-it-or-paying-for-cloud-credits.html?utm_source=openai))

## Step 5: Install and Use `MLX`

`MLX` is Apple's machine learning framework optimized for Apple Silicon, facilitating efficient on-device ML computations.

1. **Install MLX**:

   ```bash
   brew install mlx
   ```

2. **Set Up a Virtual Environment**:

   ```bash
   python3 -m venv mlx_env
   source mlx_env/bin/activate
   ```

3. **Install MLX Python Package**:

   ```bash
   pip install mlx
   ```

4. **Run a Model Using MLX**:

   ```python
   import mlx
   from mlx.models import Llama

   model = Llama.from_pretrained("mlx-community/llama-3-8b")
   output = model.generate("What is the capital of France?")
   print(output)
   ```

   This script loads the Llama 3 8B model and generates a response to the prompt.

## Performance Considerations

- **Model Size and Quantization**: Larger models require more memory. Quantized models (e.g., Q4_K_M) reduce memory usage and can run on systems with less RAM. ([eduardstal.com](https://eduardstal.com/blog/03-2025_running-llama-on-apple-silicon?utm_source=openai))
- **Thermal Management**: Running LLMs can generate significant heat. Monitor system temperatures and adjust settings (e.g., number of threads) to prevent overheating. ([alibaba.com](https://www.alibaba.com/product-insights/how-to-run-open-source-llms-locally-on-a-macbook-air-without-overheating-or-throttling.html?utm_source=openai))
- **Unified Memory Architecture**: Apple Silicon's unified memory allows efficient sharing between CPU and GPU, enhancing performance for ML tasks. ([localaimaster.com](https://localaimaster.com/blog/mac-local-ai-setup?utm_source=openai))

## Troubleshooting

- **Memory Errors**: If you encounter memory-related errors, try reducing the model size or using a more aggressive quantization.
- **Performance Issues**: Ensure that Metal support is enabled and that you're using the optimal number of threads for your system.
- **Compatibility**: Verify that the models you download are compatible with the tools you're using (e.g., `llama.cpp`, `Ollama`, `MLX`).

By following this guide, you can effectively run open-source LLMs locally on your Mac with Apple Silicon, leveraging tools like `llama.cpp`, `Ollama`, and `MLX` for efficient and private AI computations. 

---

## Sources

1. [How To Run Open-source LLMs Locally On A MacBook Air Without Overheating Or Throttling](https://www.alibaba.com/product-insights/how-to-run-open-source-llms-locally-on-a-macbook-air-without-overheating-or-throttling.html?utm_source=openai)
2. [MacでローカルLLM完全実践ガイド -Ollama / MLX / Open WebUI でAIをローカル実行- #ollama - Qiita](https://qiita.com/GeneLab_999/items/a1c92a4669a6b9acec07?utm_source=openai)
3. [How To Run A Local LLM On Your Mac Without Melting It Or Paying For Cloud Credits](https://www.alibaba.com/product-insights/how-to-run-a-local-llm-on-your-mac-without-melting-it-or-paying-for-cloud-credits.html?utm_source=openai)
4. [Running LLaMA on Apple Silicon (M2 benchmarks) | Eduard Stere](https://eduardstal.com/blog/03-2025_running-llama-on-apple-silicon?utm_source=openai)
5. [Local AI on Mac: Ollama Setup for M1/M2/M3 (2025 Guide) | Local AI Master](https://localaimaster.com/blog/mac-local-ai-setup?utm_source=openai)
