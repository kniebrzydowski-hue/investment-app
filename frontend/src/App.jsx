import { BrowserRouter, Route, Routes } from 'react-router-dom'

import Layout from './components/Layout'
import PortfolioDetailPage from './pages/PortfolioDetailPage'
import PortfoliosPage from './pages/PortfoliosPage'

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<PortfoliosPage />} />
          <Route path="/portfolios/:id" element={<PortfolioDetailPage />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}
