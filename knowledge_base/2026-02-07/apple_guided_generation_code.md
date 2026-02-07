# Apple Foundation Models guided generation tool calling structured output code example Swift developer tutorial WWDC25

> Generated 2026-02-07T00:25:30.710039+00:00

# Integrating Apple's Foundation Models Framework: Guided Generation and Tool Calling in Swift

Apple's Foundation Models framework, introduced at WWDC25, empowers developers to incorporate on-device large language models into their applications. Two pivotal features of this framework are **Guided Generation** and **Tool Calling**, which facilitate the generation of structured outputs and the extension of model capabilities through custom tools. This tutorial provides a comprehensive guide on implementing these features in Swift.

## Prerequisites

Before proceeding, ensure you have the following:

- **Hardware**: An Apple Silicon Mac.
- **Software**:
  - macOS Tahoe (or later).
  - Xcode 26 Beta (or later).
- **Developer Account**: Access to the Apple Developer Program.

These requirements are essential to leverage the Foundation Models framework effectively. ([medium.com](https://medium.com/%40amosgyamfi/foundation-models-framework-get-started-with-on-device-ai-in-xcode-26-44ca65988d12?utm_source=openai))

## Guided Generation with `@Generable` and `@Guide`

Guided Generation allows developers to direct the model to produce outputs that conform to specific Swift data structures, enhancing predictability and type safety.

### Defining a `@Generable` Struct

To begin, define a Swift struct representing the desired output and annotate it with the `@Generable` macro. This macro enables the model to generate instances of the struct directly.

```swift
import FoundationModels

@Generable
struct Itinerary {
    var title: String
    var days: [DayPlan]
}

@Generable
struct DayPlan {
    var date: String
    var activities: [String]
}
```

In this example, `Itinerary` comprises a title and an array of `DayPlan` objects, each containing a date and a list of activities. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai))

### Adding Constraints with `@Guide`

To impose constraints on the generated content, use the `@Guide` macro. This macro allows you to specify descriptions or constraints for the properties.

```swift
@Generable
struct Itinerary {
    @Guide(description: "A brief, descriptive title for the itinerary.")
    var title: String

    var days: [DayPlan]
}
```

Here, the `@Guide` macro provides a description for the `title` property, guiding the model to generate a concise and descriptive title. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai))

### Generating Structured Output

With the `@Generable` and `@Guide` annotations in place, you can prompt the model to generate structured data that conforms to your defined types.

```swift
let session = LanguageModelSession()
let prompt = "Create a 3-day itinerary for a trip to Paris."

do {
    let itinerary = try await session.respond(to: prompt, generating: Itinerary.self)
    print("Itinerary Title: \(itinerary.title)")
    for day in itinerary.days {
        print("Date: \(day.date)")
        print("Activities: \(day.activities.joined(separator: ", "))")
    }
} catch {
    print("Failed to generate itinerary: \(error)")
}
```

In this code, the model generates an `Itinerary` object based on the prompt, ensuring the output adheres to the specified structure. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai))

## Extending Model Capabilities with Tool Calling

Tool Calling enables the model to invoke custom Swift functions, allowing integration with live data or external services.

### Defining a Tool

To create a tool, define a struct that conforms to the `Tool` protocol. Specify a name, a natural language description, and implement the `call` method.

```swift
import FoundationModels
import CoreLocation
import WeatherKit

struct WeatherTool: Tool {
    var name: String { "weather" }
    var description: String { "Provides current weather information for a specified city." }

    func call(with arguments: City) async throws -> ToolOutput {
        let geocoder = CLGeocoder()
        let placemarks = try await geocoder.geocodeAddressString(arguments.name)
        guard let location = placemarks.first?.location else {
            throw NSError(domain: "WeatherToolError", code: 1, userInfo: [NSLocalizedDescriptionKey: "Location not found."])
        }

        let weatherService = WeatherService()
        let weather = try await weatherService.weather(for: location)
        let temperature = weather.currentWeather.temperature.value

        return .string("The current temperature in \(arguments.name) is \(temperature)°C.")
    }
}

@Generable
struct City {
    var name: String
}
```

In this example, `WeatherTool` retrieves the current temperature for a specified city using CoreLocation and WeatherKit. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai))

### Integrating the Tool into a Session

To make the tool available to the model, pass it during the session's initialization.

```swift
let session = LanguageModelSession(tools: [WeatherTool()])
let prompt = "What's the current weather in San Francisco?"

do {
    let response = try await session.respond(to: prompt)
    print(response.content)
} catch {
    print("Failed to get weather information: \(error)")
}
```

Here, the model can autonomously invoke the `WeatherTool` to fetch real-time weather data, enhancing its responses with up-to-date information. ([developer.apple.com](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai))

## Conclusion

By leveraging Guided Generation and Tool Calling in Apple's Foundation Models framework, developers can create applications that produce structured outputs and integrate seamlessly with external data sources. These features, introduced at WWDC25, provide a robust foundation for building intelligent, responsive, and context-aware applications in Swift.

For a visual walkthrough and further insights, consider watching the official WWDC25 session:

[WWDC25: Meet the Foundation Models framework | Apple](https://www.youtube.com/watch?v=mJMvFyBvZEk&vl=en&utm_source=openai)
 

---

## Sources

1. [Foundation Models Framework: Get Started With On-Device AI in Xcode 26 | by Amos Gyamfi | Medium](https://medium.com/%40amosgyamfi/foundation-models-framework-get-started-with-on-device-ai-in-xcode-26-44ca65988d12?utm_source=openai)
2. [Code-along: Bring on-device AI to your app using the Foundation Models framework - WWDC25 - Videos - Apple Developer](https://developer.apple.com/videos/play/wwdc2025/259/?utm_source=openai)
3. [Meet the Foundation Models framework - WWDC25 - Videos - Apple Developer](https://developer.apple.com/videos/play/wwdc2025/286/?utm_source=openai)
4. [WWDC25: Meet the Foundation Models framework | Apple](https://www.youtube.com/watch?v=mJMvFyBvZEk&vl=en&utm_source=openai)
