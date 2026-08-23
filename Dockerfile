# Use official lightweight Python image
FROM python:3.11-slim

# Set the working directory inside the cloud container
WORKDIR /app

# Copy our requirements/code into the container
COPY . /app

# Install our required Python packages
RUN pip install --no-cache-dir flask google-genai

# Expose port 8080 for Cloud Run
EXPOSE 8080

# Run our web app when the container starts
CMD ["python", "app.py"]