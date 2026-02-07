# Apple Foundation Models framework Swift tutorial code example guided generation tool calling step by step developer guide 2025 WWDC

> Generated 2026-02-07T00:20:43.880458+00:00

# Apple Foundation Models Framework: A Comprehensive Developer Guide

## Introduction

Apple's Foundation Models framework, introduced at WWDC 2025, empowers developers to integrate on-device large language models (LLMs) into their applications. This framework facilitates functionalities such as text generation, structured data output, streaming, and tool calling, all while ensuring user privacy by operating entirely on-device. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai))

## Prerequisites

Before diving into the implementation, ensure your development environment meets the following requirements:

- **Operating System**: macOS Tahoe (for development purposes)
- **Development Tools**: Xcode 26
- **Hardware**: Apple Silicon-based Mac
- **Target Platforms**: iOS 26, iPadOS 26, or macOS 26

These prerequisites are essential to leverage the full capabilities of the Foundation Models framework. ([azamsharp.medium.com](https://azamsharp.medium.com/ultimate-guide-to-the-foundation-models-framework-b16471069c6a?utm_source=openai))

## Setting Up the Project

1. **Download the Starter Project**:
   - Obtain the project files from the official Apple Developer resources.
   - Unzip the downloaded file to access the `FoundationModelsCodeAlong` folder, which contains the necessary views, models, and placeholder code.

2. **Configure Code Signing**:
   - Open the `FoundationModelsCodeAlong` project in Xcode.
   - In the Project Navigator, select the project file (the top-level blue icon).
   - Click on the `FoundationModelsCodeAlong` target.
   - Navigate to the "Signing & Capabilities" tab.
   - From the "Team" dropdown menu, select your developer team.

3. **Build and Run the App**:
   - Select "My Mac" as the run destination in the Xcode toolbar.
   - Press Command-R (⌘+R) to build and run the app.

Upon successful setup, the sample app should launch, displaying a list of featured landmarks. This serves as the foundation for integrating generative features during the development process. ([developer.apple.com](https://developer.apple.com/events/resources/code-along-205/?utm_source=openai))

## Foundation Models Framework Basics

### Creating a Language Model Session

To interact with the Foundation Models framework, initiate a `LanguageModelSession` as follows:

```swift
import FoundationModels

let session = LanguageModelSession()
```

This session serves as the primary interface for sending prompts and receiving generated content.

### Generating Text

To generate text based on a prompt:

```swift
let response = try await session.respond(to: "Generate a 3-day itinerary to Paris.")
```

This asynchronous call returns the model's generated response to the provided prompt.

### Handling Model Availability

Before making requests, verify the model's availability:

```swift
if await session.isModelAvailable {
    // Proceed with generation
} else {
    // Handle unavailability
}
```

This check ensures that the model is ready for use, allowing for appropriate user feedback if it's unavailable. ([developer.apple.com](https://developer.apple.com/events/resources/code-along-205/?utm_source=openai))

## Guided Generation

Guided generation allows developers to define the structure of the model's output, ensuring consistency and reliability.

### Defining a Generable Type

Create a Swift struct conforming to the `Generable` protocol:

```swift
import FoundationModels

struct Itinerary: Generable {
    var title: String
    var description: String
    var days: [DayPlan]
}

struct DayPlan: Generable {
    var day: Int
    var activities: [String]
}
```

This defines the expected structure for the generated content.

### Generating Structured Data

Use the `generate` method to obtain structured data:

```swift
let itinerary: Itinerary = try await session.generate(
    prompt: "Create a 3-day itinerary for Paris.",
    type: Itinerary.self
)
```

This approach ensures the output adheres to the specified `Itinerary` structure. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai))

## Tool Calling

Tool calling enables the model to invoke custom functions within your app, allowing for dynamic data retrieval and processing.

### Defining a Tool

Implement a tool by conforming to the `Tool` protocol:

```swift
import FoundationModels

struct WeatherTool: Tool {
    let name = "weather"
    let description = "Provides current weather information for a specified city."

    func call(with input: City) async throws -> ToolOutput {
        // Fetch weather data using WeatherKit or another API
        let weatherInfo = "Sunny, 25°C"
        return .string(weatherInfo)
    }
}
```

This tool fetches weather information for a given city.

### Integrating the Tool into the Session

Add the tool to the session during initialization:

```swift
let weatherTool = WeatherTool()
let session = LanguageModelSession(tools: [weatherTool])
```

The model can now autonomously decide when to invoke the tool based on the context of the prompts. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai))

## Streaming Output

Streaming allows the app to display partial results as they are generated, enhancing user experience by providing immediate feedback.

### Implementing Streaming

To handle streaming output:

```swift
for try await partialItinerary in session.stream(
    prompt: "Generate a 3-day itinerary for Paris.",
    type: Itinerary.self
) {
    // Update UI with partialItinerary
}
```

This approach updates the UI incrementally as new data arrives. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai))

## Performance Optimization

Optimizing the performance of your app when integrating the Foundation Models framework is crucial for a responsive user experience.

### Prewarming the Model

Preloading the model can reduce initial latency:

```swift
await session.prewarmModel()
```

Call this method before the user initiates a request to ensure the model is ready.

### Reducing Token Count

Optimize prompts by excluding unnecessary schema information:

```swift
let response = try await session.respond(
    to: "Generate a 3-day itinerary for Paris.",
    includeSchemaInPrompt: false
)
```

This reduces the token count, leading to faster responses. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai))

## Conclusion

The Foundation Models framework offers a robust set of tools for integrating on-device AI capabilities into your applications. By following this guide, developers can effectively implement text generation, structured data output, tool calling, and streaming features, all while maintaining optimal performance and user privacy.

For a more in-depth understanding and practical demonstrations, refer to the official WWDC 2025 sessions:

- [Meet the Foundation Models framework](https://developer.apple.com/videos/play/wwdc2025/286/)
- [Code-along: Bring on-device AI to your app using the Foundation Models framework](https://developer.apple.com/videos/play/wwdc2025/259/)

These resources provide comprehensive insights and code examples to further enhance your development experience with the Foundation Models framework. 

---

## Sources

1. [Meet the Foundation Models framework - WWDC25 - Videos - Apple Developer](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai)
2. [Ultimate Guide to the Foundation Models Framework | by Mohammad Azam | Jun, 2025 | Medium](https://azamsharp.medium.com/ultimate-guide-to-the-foundation-models-framework-b16471069c6a?utm_source=openai)
3. [Meet with Apple - Apple Developer](https://developer.apple.com/events/resources/code-along-205/?utm_source=openai)
4. [Code-along: Bring on-device AI to your app using the Foundation Models framework - WWDC25 - Videos - Apple Developer](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai)
