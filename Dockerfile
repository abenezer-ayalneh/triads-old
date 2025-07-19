# Use an official NGINX image as the base
FROM nginx:latest

# Install fcgiwrap for CGI execution
RUN apt-get update && apt-get install -y \
    spawn-fcgi \
    fcgiwrap \
    perl \
    libdbi-perl \
    libdbd-pg-perl \
    libjson-perl \
    libcgi-pm-perl \
    libhtml-parser-perl && \
    rm -rf /var/lib/apt/lists/*

# Copy custom nginx configuration
COPY nginx.conf /etc/nginx/nginx.conf

# Set up directories for CGI and static files
WORKDIR /var/www/html
COPY . ./

# Ensure scripts in the html folder are executable
RUN chmod +x /var/www/html/*

# Expose port 80 for HTTP
EXPOSE 80

# Start nginx and fcgiwrap
CMD ["/bin/bash", "-c", "spawn-fcgi -s /var/run/fcgiwrap.socket -U www-data -G www-data /usr/sbin/fcgiwrap && nginx -g 'daemon off;'"]
