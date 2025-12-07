document.addEventListener('DOMContentLoaded', function() {

    const cityInput = document.getElementById('cityInput');
    const countryInput = document.getElementById('countryInput');
    const searchButton = document.getElementById('searchButton');
    const weatherDisplay = document.getElementById('weatherDisplay');
    const newsDisplay = document.getElementById('newsDisplay');

    async function fetchDashboard() {
        // Get the values typed by the user
        const city = cityInput.value.trim();
        const country = countryInput.value.trim().toUpperCase();

        // Very basic validation: check if city is not empty
        if (!city) {
            alert('Please enter a city name.');
            return;
        }
        console.log('Searching for:', city, country);
        

weatherDisplay.innerHTML = `
    <div class="loading">
        <div class="spinner"></div>
        <p>Fetching weather for <strong>${city}, ${country}</strong>...</p>
    </div>
`;
newsDisplay.innerHTML = `
    <div class="loading">
        <div class="spinner"></div>
        <p>Fetching news for <strong>${country}</strong>...</p>
    </div>
`;
      try {
        // 4. CALL OUR FASTAPI BACKEND (This is the new, important part)
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 15000); // This line stays here
        
        const response = await fetch(
            `/api/dashboard?city=${encodeURIComponent(city)}&country=${encodeURIComponent(country)}`,
            { signal: controller.signal }
        );
        clearTimeout(timeoutId);

            
            // Check if the response from the server is OK
            if (!response.ok) {
                throw new Error(`Server error: ${response.status}`);
            }
            
            // Parse the JSON data from the server
            const data = await response.json();
            
            // 5. UPDATE THE PAGE WITH THE DATA FROM OUR BACKEND
            // Update weather panel
            weatherDisplay.innerHTML = `
                <div class="weather-card">
                    <h3>${data.location}</h3>
                    <p class="temp">${data.weather.temp}°C</p>
                    <p class="desc">${data.weather.description}</p>
                    <p class="humi">Humidity: ${data.weather.humidity}%</p>
                </div>
            `;
            
            // Update news panel
            let newsHTML = '<ul class="news-list">';
            data.news.forEach(item => {
                newsHTML += `
                    <li>
                        <a href="${item.url}" target="_blank">${item.title}</a>
                        <span class="source"> - ${item.source}</span>
                    </li>
                `;
            });
            newsHTML += '</ul>';
            newsDisplay.innerHTML = newsHTML;
            
            console.log('Data received from backend:', data);
            
        } catch (error) {
            clearTimeout(timeoutId); // Clear timeout if error occurs
            // 6. HANDLE ERRORS GRACEFULLY
            console.error('Fetch error:', error);
            
            if (error.name === 'AbortError') {
                weatherDisplay.innerHTML = `<p class="error">⏰ Request timeout. The server is taking too long. Try again or check your connection.</p>`;
                newsDisplay.innerHTML = `<p class="error">Request timed out after 15 seconds.</p>`;
            } else {
                weatherDisplay.innerHTML = `<p class="error">❌ Failed to fetch data. Please check your connection and try again.</p>`;
                newsDisplay.innerHTML = `<p class="error">Error: ${error.message}</p>`;
            }
        }
    }

      searchButton.addEventListener('click', fetchDashboard);
      });


