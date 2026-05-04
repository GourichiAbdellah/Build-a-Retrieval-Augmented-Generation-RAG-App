# Frontend React avec Vite (Exercice 5)

Ce dossier propose de remplacer Streamlit par une architecture React moderne offrant potentiellement une meilleure expérience utilisateur.

## 1. Initialiser le projet (dans le terminal)
```bash
npm create vite@latest rag-frontend -- --template react
cd rag-frontend
npm install axios
```

## 2. `App.jsx`
Supprimez le code par défaut et remplacez-le par ce composant:

```jsx
import { useState } from 'react'
import axios from 'axios'

function App() {
  const [question, setQuestion] = useState('')
  const [response, setResponse] = useState(null)
  const [loading, setLoading] = useState(false)

  const askQuestion = async () => {
    if (!question) return
    setLoading(true)
    try {
      const res = await axios.post('http://localhost:8000/ask', { question })
      setResponse(res.data)
    } catch (error) {
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  const sendFeedback = async (isUseful) => {
    if (!response) return
    await axios.post('http://localhost:8000/feedback', {
      question, answer: response.answer, is_useful: isUseful
    })
    alert('Merci !')
  }

  return (
    <div style={{ padding: '2rem', maxWidth: '800px', margin: '0 auto' }}>
      <h1>🌍 RAG Demo — IPCC AR6</h1>
      
      <div style={{ display: 'flex', gap: '10px' }}>
        <input 
          style={{ flex: 1, padding: '0.5rem' }}
          value={question} 
          onChange={e => setQuestion(e.target.value)} 
          placeholder="Posez votre question..." 
        />
        <button onClick={askQuestion} disabled={loading}>Demander</button>
      </div>

      {loading && <p>Recherche en cours...</p>}
      
      {response && (
        <div style={{ marginTop: '2rem' }}>
          <h3>Réponse:</h3>
          <p>{response.answer}</p>
          
          <h4>Sources:</h4>
          <ul>
            {response.sources.map((src, i) => (
              <li key={i}><strong>Page {(src.page || 0) + 1}</strong>: {src.source.split(/[\\/]/).pop()}</li>
            ))}
          </ul>

          <div style={{ marginTop: '1rem', borderTop: '1px solid #ccc', paddingTop: '1rem' }}>
            <span>Est-ce utile ? </span>
            <button onClick={() => sendFeedback(true)}>👍</button>
            <button onClick={() => sendFeedback(false)}>👎</button>
          </div>
        </div>
      )}
    </div>
  )
}
export default App
```

## 3. Lancer l'application
```bash
npm run dev
```