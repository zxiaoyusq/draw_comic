import { Routes, Route } from 'react-router-dom'
import { Toaster } from 'sonner'
import HomePage from './pages/HomePage'
import UploadPage from './pages/UploadPage'
import RecognitionPage from './pages/RecognitionPage'
import AnimationEditorPage from './pages/AnimationEditorPage'
import GalleryPage from './pages/GalleryPage'
import ProfilePage from './pages/ProfilePage'

function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-50 to-blue-50">
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/upload" element={<UploadPage />} />
        <Route path="/recognition" element={<RecognitionPage />} />
        <Route path="/editor" element={<AnimationEditorPage />} />
        <Route path="/gallery" element={<GalleryPage />} />
        <Route path="/profile" element={<ProfilePage />} />
      </Routes>
      <Toaster position="top-center" />
    </div>
  )
}

export default App