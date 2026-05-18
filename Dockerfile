# Use the official Python image from the Docker Hub
FROM python:3.12-slim

# Set the working directory in the container
WORKDIR /app

# Copy requirements.txt first to leverage Docker cache
COPY requirements.txt ./

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Install curl to fetch Supercronic
RUN apt-get update && apt-get install -y curl

# Download and install Supercronic
RUN curl -Lo /usr/local/bin/supercronic https://github.com/aptible/supercronic/releases/latest/download/supercronic-linux-amd64
RUN chmod +x /usr/local/bin/supercronic

# Copy the rest of the application code
COPY . .

# Add crontab file
COPY crontab /etc/crontab

# Use Supercronic to run cron jobs
CMD [ "/usr/local/bin/supercronic", "/etc/crontab" ]
