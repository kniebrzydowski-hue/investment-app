import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import { api } from '../api'

export default function PortfoliosPage() {
  const [portfolios, setPortfolios] = useState([])
  const [form, setForm] = useState({ name: '', description: '' })
  const [error, setError] = useState('')

  async function loadPortfolios() {
    const data = await api('/portfolios')
    setPortfolios(data)
  }

  useEffect(() => {
    loadPortfolios().catch((err) => setError(err.message))
  }, [])

  async function onSubmit(event) {
    event.preventDefault()
    setError('')
    try {
      await api('/portfolios', {
        method: 'POST',
        body: JSON.stringify(form),
      })
      setForm({ name: '', description: '' })
      await loadPortfolios()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="space-y-6">
      <section className="rounded bg-white p-4 shadow">
        <h2 className="mb-3 text-lg font-semibold">Create Portfolio</h2>
        <form className="grid gap-3 md:grid-cols-2" onSubmit={onSubmit}>
          <input
            className="rounded border px-3 py-2"
            placeholder="Portfolio name"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            required
          />
          <input
            className="rounded border px-3 py-2"
            placeholder="Description"
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
          />
          <button className="rounded bg-sky-600 px-4 py-2 text-white md:col-span-2" type="submit">
            Create
          </button>
        </form>
        {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
      </section>

      <section className="rounded bg-white p-4 shadow">
        <h2 className="mb-3 text-lg font-semibold">Portfolios</h2>
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b">
              <th className="py-2">Name</th>
              <th>Description</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {portfolios.map((portfolio) => (
              <tr key={portfolio.id} className="border-b">
                <td className="py-2 font-medium">{portfolio.name}</td>
                <td>{portfolio.description || '-'}</td>
                <td>
                  <Link className="text-sky-700" to={`/portfolios/${portfolio.id}`}>
                    View
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  )
}
