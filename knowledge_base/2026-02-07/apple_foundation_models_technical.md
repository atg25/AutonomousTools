# Apple Foundation Models AFM on-device 3B parameter model architecture training data technical details 2024 2025

> Generated 2026-02-07T00:10:14.303688+00:00

# Apple Foundation Models (AFM): On-Device 3B Parameter Model Technical Report

## Introduction

Apple's Foundation Models (AFM) represent a significant advancement in integrating artificial intelligence directly into Apple devices. This report focuses on the on-device 3 billion parameter (3B) model, detailing its architecture, training data, optimization techniques, and performance evaluations.

## Model Architecture

The on-device AFM is meticulously designed to balance performance and efficiency, ensuring seamless operation on Apple silicon.

### Key Architectural Features

- **KV-Cache Sharing**: The model is divided into two blocks with a 5:3 depth ratio. Block 1 comprises 62.5% of the transformer layers, while Block 2 contains the remaining 37.5% with key and value projections removed. This structure reduces KV cache memory usage by 37.5% and decreases time-to-first-token latency by approximately 37.5%. ([royfactory.net](https://royfactory.net/posts/ai/202512/apple-intelligence-tech-report-2025/?utm_source=openai))

- **2-Bit Quantization-Aware Training (QAT)**: To enhance efficiency, the model employs 2-bit QAT, which involves simulating the effects of 2-bit quantization during training. This approach includes a learnable scaling factor that fine-tunes the quantization range for each weight tensor, effectively reducing model size and computational demands without significant quality loss. ([infoq.com](https://www.infoq.com/news/2025/07/apple-foundation-models-ios26/?utm_source=openai))

## Training Data

Apple emphasizes a responsible approach to data sourcing for training the AFM models.

### Data Sources

- **Publicly Available Data**: Information gathered through responsible web crawling.

- **Licensed Corpora**: Data obtained from publishers under licensing agreements.

- **Synthetic Data**: High-quality data generated to supplement training.

Notably, Apple ensures that no private user data is included in the training datasets, aligning with its commitment to user privacy. ([techcrunch.com](https://techcrunch.com/2024/07/29/apple-says-it-took-a-responsible-approach-to-training-its-apple-intelligence-models/?utm_source=openai))

## Optimization Techniques

To further enhance the model's efficiency and performance, several optimization strategies are implemented:

- **Quantization**:
  - **Decoder Weights**: Compressed to 2 bits per weight using QAT with learnable weight clipping and weight initialization.
  - **Embedding Table**: Quantized to 4 bits per weight through joint training with base weights using QAT.
  - **KV Cache**: Quantized to 8 bits per weight.

- **Adapter Recovery**: Low-rank adapters are trained using additional data to recover any quality loss due to compression steps. ([machinelearning.apple.com](https://machinelearning.apple.com/research/apple-foundation-models-2025-updates?utm_source=openai))

## Performance Evaluation

The on-device AFM model undergoes rigorous evaluation to ensure its capabilities meet Apple's high standards.

### Benchmark Results

- **Massive Multitask Language Understanding (MMLU)**: 67.85%
- **Multilingual Massive Multitask Language Understanding (MMMLU)**: 60.60%
- **Multilingual Grade School Math (MGSM)**: 74.91%

These results demonstrate that the AFM on-device model outperforms comparable models like Qwen-2.5-3B and Gemma-3-4B on MMLU and MMMLU benchmarks. ([sipotra.it](https://www.sipotra.it/wp-content/uploads/2025/08/Apple-Intelligence-Foundation-Language-Models-Tech-Report-2025.pdf?utm_source=openai))

## Developer Integration

Apple provides a Foundation Models framework that seamlessly integrates with Swift, enabling developers to leverage the on-device 3B parameter model efficiently.

### Framework Features

- **Guided Generation**: Ensures consistent response formats for reliable application integration.
- **Tool Provisioning**: Allows models to call back into the app for additional information, enhancing processing accuracy.

The framework is available with iOS 26, iPadOS 26, and macOS 26, supporting any Apple Intelligence-compatible device. ([apple.com](https://www.apple.com/pt/newsroom/2025/09/apples-foundation-models-framework-unlocks-new-intelligent-app-experiences/?utm_source=openai))

## Conclusion

Apple's on-device 3B parameter Foundation Model exemplifies a harmonious blend of advanced AI capabilities and efficient design, tailored for seamless integration into Apple devices. Through innovative architecture, responsible data practices, and robust optimization techniques, Apple continues to set a high standard for on-device AI performance and user privacy. 

---

## Sources

1. [Apple's AI Model Training Report: Revolutionary Architecture and Transparent Development | Royfactory](https://royfactory.net/posts/ai/202512/apple-intelligence-tech-report-2025/?utm_source=openai)
2. [Apple Shares Details on Upcoming AI Foundation Models for iOS 26 - InfoQ](https://www.infoq.com/news/2025/07/apple-foundation-models-ios26/?utm_source=openai)
3. [Apple says it took a 'responsible' approach to training its Apple Intelligence models | TechCrunch](https://techcrunch.com/2024/07/29/apple-says-it-took-a-responsible-approach-to-training-its-apple-intelligence-models/?utm_source=openai)
4. [Updates to Apple’s On-Device and Server Foundation Language Models - Apple Machine Learning Research](https://machinelearning.apple.com/research/apple-foundation-models-2025-updates?utm_source=openai)
5. [Apple Intelligence Foundation](https://www.sipotra.it/wp-content/uploads/2025/08/Apple-Intelligence-Foundation-Language-Models-Tech-Report-2025.pdf?utm_source=openai)
6. [Apple’s Foundation Models framework unlocks new intelligent app experiences - Apple (PT)](https://www.apple.com/pt/newsroom/2025/09/apples-foundation-models-framework-unlocks-new-intelligent-app-experiences/?utm_source=openai)
