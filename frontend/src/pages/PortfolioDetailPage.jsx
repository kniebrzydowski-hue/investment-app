import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import { API_URL, api } from '../api'

const TX_TYPES = ['BUY', 'SELL', 'DIVIDEND', 'FEE']

export default function PortfolioDetailPage() {
  const { id } = useParams()
  const [assets, setAssets] = useState([])
  const [positions, setPositions] = useState([])
  const [transactions, setTransactions] = useState([])
  const [error, setError] = useState('')
  const [assetForm, setAssetForm] = useState({ symbol: '', name: '' })
  const [txForm, setTxForm] = useState({
    portfolio_id: Number(id),
    asset_id: '',
    type: 'BUY',
    quantity: '',
    price: '',
    amount: '',
    fee: '0',
    note: '',
  })

  async function loadData() {
    const [assetsRes, positionsRes, txRes] = await Promise.all([
      api('/assets'),
      api(`/portfolios/${id}/positions`),
      api(`/transactions?portfolio_id=${id}`),
    ])
    setAssets(assetsRes)
    setPositions(positionsRes)
    setTransactions(txRes)
  }

  useEffect(() => {
    loadData().catch((err) => setError(err.message))
  }, [id])

  async function createAsset(event) {
    event.preventDefault()
    try {
      setError('')
      await api('/assets', { method: 'POST', body: JSON.stringify(assetForm) })
      setAssetForm({ symbol: '', name: '' })
      await loadData()
    } catch (err) {
      setError(err.message)
    }
  }

  async function addTransaction(event) {
    event.preventDefault()
    try {
      setError('')
      await api('/transactions', {
        method: 'POST',
        body: JSON.stringify({
          portfolio_id: Number(id),
          asset_id: txForm.asset_id ? Number(txForm.asset_id) : null,
          type: txForm.type,
          quantity: txForm.quantity ? Number(txForm.quantity) : null,
          price: txForm.price ? Number(txForm.price) : null,
          amount: txForm.amount ? Number(txForm.amount) : null,
          fee: txForm.fee ? Number(txForm.fee) : 0,
          note: txForm.note || null,
        }),
      })
      setTxForm({ ...txForm, quantity: '', price: '', amount: '', fee: '0', note: '' })
      await loadData()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <Link className="text-sky-700" to="/">← Back</Link>
        <a
          className="rounded bg-emerald-600 px-3 py-2 text-sm text-white"
          href={`${API_URL}/portfolios/${id}/export.csv`}
        >
          Download CSV
        </a>
      </div>

      {error && <p className="rounded bg-red-100 p-2 text-sm text-red-700">{error}</p>}

      <section className="rounded bg-white p-4 shadow">
        <h2 className="mb-3 text-lg font-semibold">Add Asset</h2>
        <form className="grid gap-3 md:grid-cols-3" onSubmit={createAsset}>
          <input
            className="rounded border px-3 py-2"
            placeholder="Symbol"
            value={assetForm.symbol}
            onChange={(e) => setAssetForm({ ...assetForm, symbol: e.target.value.toUpperCase() })}
            required
          />
          <input
            className="rounded border px-3 py-2"
            placeholder="Name"
            value={assetForm.name}
            onChange={(e) => setAssetForm({ ...assetForm, name: e.target.value })}
            required
          />
          <button className="rounded bg-sky-600 px-4 py-2 text-white" type="submit">Create Asset</button>
        </form>
      </section>

      <section className="rounded bg-white p-4 shadow">
        <h2 className="mb-3 text-lg font-semibold">Add Transaction</h2>
        <form className="grid gap-3 md:grid-cols-4" onSubmit={addTransaction}>
          <select
            className="rounded border px-3 py-2"
            value={txForm.type}
            onChange={(e) => setTxForm({ ...txForm, type: e.target.value })}
          >
            {TX_TYPES.map((type) => <option key={type}>{type}</option>)}
          </select>
          <select
            className="rounded border px-3 py-2"
            value={txForm.asset_id}
            onChange={(e) => setTxForm({ ...txForm, asset_id: e.target.value })}
          >
            <option value="">No asset</option>
            {assets.map((asset) => (
              <option key={asset.id} value={asset.id}>{asset.symbol}</option>
            ))}
          </select>
          <input className="rounded border px-3 py-2" placeholder="Quantity" value={txForm.quantity} onChange={(e) => setTxForm({ ...txForm, quantity: e.target.value })} />
          <input className="rounded border px-3 py-2" placeholder="Price" value={txForm.price} onChange={(e) => setTxForm({ ...txForm, price: e.target.value })} />
          <input className="rounded border px-3 py-2" placeholder="Amount" value={txForm.amount} onChange={(e) => setTxForm({ ...txForm, amount: e.target.value })} />
          <input className="rounded border px-3 py-2" placeholder="Fee" value={txForm.fee} onChange={(e) => setTxForm({ ...txForm, fee: e.target.value })} />
          <input className="rounded border px-3 py-2 md:col-span-2" placeholder="Note" value={txForm.note} onChange={(e) => setTxForm({ ...txForm, note: e.target.value })} />
          <button className="rounded bg-emerald-600 px-4 py-2 text-white md:col-span-2" type="submit">Save Transaction</button>
        </form>
      </section>

      <section className="rounded bg-white p-4 shadow">
        <h2 className="mb-3 text-lg font-semibold">Positions</h2>
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b">
              <th className="py-2">Asset</th>
              <th>Qty</th>
              <th>Avg Cost</th>
              <th>Last Price</th>
            </tr>
          </thead>
          <tbody>
            {positions.map((position) => (
              <tr key={position.asset_id} className="border-b">
                <td className="py-2">{position.symbol}</td>
                <td>{position.quantity}</td>
                <td>{position.avg_cost}</td>
                <td>{position.last_price ?? '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="rounded bg-white p-4 shadow">
        <h2 className="mb-3 text-lg font-semibold">Transactions</h2>
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b">
              <th className="py-2">Date</th>
              <th>Type</th>
              <th>Asset</th>
              <th>Qty</th>
              <th>Price</th>
              <th>Amount</th>
            </tr>
          </thead>
          <tbody>
            {transactions.map((tx) => {
              const asset = assets.find((a) => a.id === tx.asset_id)
              return (
                <tr key={tx.id} className="border-b">
                  <td className="py-2">{new Date(tx.occurred_at).toLocaleDateString()}</td>
                  <td>{tx.type}</td>
                  <td>{asset?.symbol || '-'}</td>
                  <td>{tx.quantity ?? '-'}</td>
                  <td>{tx.price ?? '-'}</td>
                  <td>{tx.amount ?? '-'}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </section>
    </div>
  )
}
