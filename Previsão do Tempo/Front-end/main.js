const cityInput = document.getElementById("cityInput");
const searchButton = document.getElementById("searchButton");
const weatherResult = document.getElementById("weatherResult");

searchButton.addEventListener("click", async () => {
  const city = cityInput.value.trim();
  if (!city) return;

  weatherResult.textContent = "Buscando...";

  try {
    const response = await fetch(
      `http://localhost:5000/weather?city=${encodeURIComponent(city)}`
    );
    const data = await response.json();

    if (!response.ok || data.error) {
      weatherResult.textContent = `Erro: ${data.error || response.statusText}`;
      return;
    }

    weatherResult.innerHTML = `
      <p>Cidade: ${data.city}</p>
      <p>Temperatura: ${data.temp}°C</p>
      <p>Clima: ${data.description}</p>
    `;
  } catch (error) {
    weatherResult.textContent = "Erro ao conectar com o servidor.";
    console.error(error);
  }
});
