# Apple Foundation Models framework Swift guided generation tool calling WWDC 2025 code examples developer guide

> Generated 2026-02-07T00:14:47.015342+00:00

# Apple Foundation Models Framework: Swift Guided Generation and Tool Calling

## Introduction

Apple's Foundation Models framework, introduced at WWDC 2025, empowers developers to integrate on-device large language models (LLMs) into their applications. This framework is deeply integrated with Swift, facilitating the creation of intelligent, privacy-centric app experiences. ([apple.com](https://www.apple.com/newsroom/2025/06/apple-supercharges-its-tools-and-technologies-for-developers/?utm_source=openai))

## Key Features

### Guided Generation

Guided generation ensures that the model's outputs adhere to specific structures, enhancing reliability and predictability. By leveraging Swift's type system, developers can define custom data structures that the model populates, resulting in type-safe and structured outputs. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai))

**Implementation Steps:**

1. **Define a Generable Type:** Use the `@Generable` macro to create a Swift struct representing the desired output format.

   ```swift
   @Generable
   struct Itinerary {
       var title: String
       var description: String
       var dayPlans: [DayPlan]
   }
   ```

2. **Initiate a Generation Request:** Create a session and request the model to generate content conforming to the defined type.

   ```swift
   let session = LanguageModelSession()
   let itinerary: Itinerary = try await session.generate()
   ```

This approach allows prompts to focus on desired behavior rather than output formatting, simplifying development and improving model accuracy. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai))

### Tool Calling

Tool calling extends the model's capabilities by enabling it to invoke custom Swift functions, allowing integration with live data sources or system services. This feature is particularly useful for providing the model with real-time information or performing specific actions within the app. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai))

**Implementation Steps:**

1. **Define a Tool:** Create a struct conforming to the `Tool` protocol, specifying the tool's name, description, and call function.

   ```swift
   struct PointsOfInterestTool: Tool {
       let name = "pointsOfInterest"
       let description = "Fetches points of interest for a given landmark."

       func call(with input: String) async throws -> [PointOfInterest] {
           // Implementation using MapKit or other services
       }
   }
   ```

2. **Integrate the Tool into the Session:** Pass the tool instance to the model's session initializer.

   ```swift
   let tool = PointsOfInterestTool()
   let session = LanguageModelSession(tools: [tool])
   ```

The model autonomously decides when and how often to invoke the tool, seamlessly integrating its outputs into the generated content. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai))

## Developer Resources

Apple provides comprehensive resources to assist developers in leveraging the Foundation Models framework:

- **WWDC 2025 Sessions:**
  - *Meet the Foundation Models Framework:* An overview of the framework's capabilities and integration strategies. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai))
  - *Code-Along: Bring On-Device AI to Your App Using the Foundation Models Framework:* A hands-on session demonstrating practical implementation. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai))

- **Sample Code:**
  - Example applications showcasing the framework's features are available on GitHub. ([github.com](https://github.com/rudrankriyam/Foundation-Models-Framework-Example?utm_source=openai))

- **Documentation:**
  - Detailed guides and API references are accessible through Apple's developer portal.

## Conclusion

The Foundation Models framework offers a robust and efficient means for developers to incorporate advanced AI capabilities into their Swift applications. By utilizing guided generation and tool calling, developers can create intelligent, responsive, and privacy-focused user experiences.

For a visual overview and further insights, consider watching the "Meet the Foundation Models Framework" session from WWDC 2025:

[WWDC25: Meet the Foundation Models framework | Apple](https://www.youtube.com/live/mJMvFyBvZEk?utm_source=openai)
 

---

## Sources

1. [Apple supercharges its tools and technologies for developers - Apple](https://www.apple.com/newsroom/2025/06/apple-supercharges-its-tools-and-technologies-for-developers/?utm_source=openai)
2. [Meet the Foundation Models framework - WWDC25 - Videos - Apple Developer](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai)
3. [Meet the Foundation Models framework - WWDC25 - Videos - Apple Developer](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai)
4. [Code-along: Bring on-device AI to your app using the Foundation Models framework - WWDC25 - Videos - Apple Developer](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai)
5. [Code-along: Bring on-device AI to your app using the Foundation Models framework - WWDC25 - Videos - Apple Developer](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai)
6. [Meet the Foundation Models framework - WWDC25 - Videos - Apple Developer](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai)
7. [Code-along: Bring on-device AI to your app using the Foundation Models framework - WWDC25 - Videos - Apple Developer](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai)
8. [GitHub - rudrankriyam/Foundation-Models-Framework-Example: Example apps for Foundation Models Framework in iOS 26 and macOS 26](https://github.com/rudrankriyam/Foundation-Models-Framework-Example?utm_source=openai)
9. [WWDC25: Meet the Foundation Models framework | Apple](https://www.youtube.com/live/mJMvFyBvZEk?utm_source=openai)
