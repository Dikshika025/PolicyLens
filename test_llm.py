from google import genai

# Connect to Gemini
client = genai.Client()

# Ask the AI a question
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="What is a contradiction in an HR policy? Explain in simple words."
)

# Display the AI response
print(response.text)