FROM node:22.14.0-alpine

RUN mkdir /app
WORKDIR /app

COPY package.json /app/
RUN npm install --include=dev

# Install 'nodemon' package.
RUN npm install nodemon

COPY . /app/

ENV PATH=/app/node_modules/.bin:$PATH

RUN mkdir /data

EXPOSE 8080

# Execute the command to run development server of vue/cli using 'nodemon', after specify the files to track and to
# watch only, in my case only want 'src' file of vue application to watch, and track changes in files with:
# .js, .css and .vue extension. 
CMD ["node", "/app/node_modules/@vue/cli-service/bin/vue-cli-service.js", "serve"]
