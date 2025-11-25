/**
 * Simple HTTP client for making requests to the Python AI agent
 * 
 * Uses libcurl for HTTP operations
 */

#ifndef HTTP_CLIENT_HPP
#define HTTP_CLIENT_HPP

#include <string>
#include <curl/curl.h>
#include "logger.hpp"

/**
 * HTTP response structure
 */
struct HttpResponse {
    bool success;
    int status_code;
    std::string body;
    std::string error_message;
};

/**
 * Simple HTTP client using libcurl
 */
class HttpClient {
private:
    std::string base_url;
    
    /**
     * Callback function for writing response data
     */
    static size_t write_callback(void* contents, size_t size, size_t nmemb, void* userp) {
        ((std::string*)userp)->append((char*)contents, size * nmemb);
        return size * nmemb;
    }
    
public:
    /**
     * Constructor
     */
    HttpClient(const std::string& url) : base_url(url) {
        curl_global_init(CURL_GLOBAL_DEFAULT);
    }
    
    /**
     * Destructor
     */
    ~HttpClient() {
        curl_global_cleanup();
    }
    
    /**
     * Make GET request
     */
    HttpResponse get(const std::string& path) {
        HttpResponse response;
        response.success = false;
        response.status_code = 0;
        
        CURL* curl = curl_easy_init();
        if (!curl) {
            response.error_message = "Failed to initialize CURL";
            Logger::error(response.error_message);
            return response;
        }
        
        std::string url = base_url + path;
        std::string response_body;
        
        Logger::debug("GET request to: " + url);
        
        curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
        curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, write_callback);
        curl_easy_setopt(curl, CURLOPT_WRITEDATA, &response_body);
        curl_easy_setopt(curl, CURLOPT_TIMEOUT, 10L);
        
        CURLcode res = curl_easy_perform(curl);
        
        if (res != CURLE_OK) {
            response.error_message = std::string("CURL error: ") + curl_easy_strerror(res);
            Logger::error(response.error_message);
        } else {
            long http_code = 0;
            curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &http_code);
            
            response.success = true;
            response.status_code = static_cast<int>(http_code);
            response.body = response_body;
            
            Logger::debug("Response status: " + std::to_string(http_code));
            Logger::debug("Response body length: " + std::to_string(response_body.length()));
        }
        
        curl_easy_cleanup(curl);
        return response;
    }
    
    /**
     * Make POST request with JSON body
     */
    HttpResponse post(const std::string& path, const std::string& json_body) {
        HttpResponse response;
        response.success = false;
        response.status_code = 0;
        
        CURL* curl = curl_easy_init();
        if (!curl) {
            response.error_message = "Failed to initialize CURL";
            Logger::error(response.error_message);
            return response;
        }
        
        std::string url = base_url + path;
        std::string response_body;
        
        Logger::debug("POST request to: " + url);
        Logger::debug("Request body length: " + std::to_string(json_body.length()));
        
        struct curl_slist* headers = NULL;
        headers = curl_slist_append(headers, "Content-Type: application/json");
        
        curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
        curl_easy_setopt(curl, CURLOPT_POST, 1L);
        curl_easy_setopt(curl, CURLOPT_HTTPHEADER, headers);
        curl_easy_setopt(curl, CURLOPT_POSTFIELDS, json_body.c_str());
        curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, write_callback);
        curl_easy_setopt(curl, CURLOPT_WRITEDATA, &response_body);
        curl_easy_setopt(curl, CURLOPT_TIMEOUT, 120L);  // 2 minutes for training
        
        CURLcode res = curl_easy_perform(curl);
        
        if (res != CURLE_OK) {
            response.error_message = std::string("CURL error: ") + curl_easy_strerror(res);
            Logger::error(response.error_message);
        } else {
            long http_code = 0;
            curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &http_code);
            
            response.success = true;
            response.status_code = static_cast<int>(http_code);
            response.body = response_body;
            
            Logger::debug("Response status: " + std::to_string(http_code));
            Logger::debug("Response body length: " + std::to_string(response_body.length()));
        }
        
        curl_slist_free_all(headers);
        curl_easy_cleanup(curl);
        return response;
    }
};

#endif // HTTP_CLIENT_HPP
