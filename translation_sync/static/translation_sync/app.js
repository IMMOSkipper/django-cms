// Vue 3 Multilingual Sync Management Panel
const { createApp, ref, computed, onMounted } = Vue;

const app = createApp({
  setup() {
    const pages = ref([]);
    const loading = ref(false);
    const sourceLanguage = ref('en');
    const targetLanguage = ref('fr');
    const selectedPages = ref([]);
    const diffView = ref(null);
    const showDiffModal = ref(false);

    // Fetch all pages with translation status
    const fetchPages = async () => {
      loading.value = true;
      try {
        const response = await axios.get('/translation-sync/api/translations/');
        pages.value = response.data;
      } catch (error) {
        console.error('Error fetching pages:', error);
      } finally {
        loading.value = false;
      }
    };

    // Copy translation for a single page
    const copyTranslation = async (pageId) => {
      try {
        await axios.post(`/translation-sync/api/translations/${pageId}/copy_translation/`, {
          source_language: sourceLanguage.value,
          target_language: targetLanguage.value
        });
        alert('Translation copied successfully!');
        fetchPages();
      } catch (error) {
        console.error('Error copying translation:', error);
        alert('Error copying translation');
      }
    };

    // Batch sync translations
    const batchSync = async () => {
      if (selectedPages.value.length === 0) {
        alert('Please select at least one page');
        return;
      }
      try {
        await axios.post('/translation-sync/api/translations/batch_sync/', {
          page_ids: selectedPages.value,
          source_language: sourceLanguage.value,
          target_language: targetLanguage.value
        });
        alert('Batch sync completed!');
        selectedPages.value = [];
        fetchPages();
      } catch (error) {
        console.error('Error batch syncing:', error);
        alert('Error batch syncing');
      }
    };

    // Show translation differences
    const showTranslationDiff = async (pageId) => {
      try {
        const response = await axios.get(`/translation-sync/api/translations/${pageId}/translation_diff/`, {
          params: {
            source_language: sourceLanguage.value,
            target_language: targetLanguage.value
          }
        });
        diffView.value = response.data;
        showDiffModal.value = true;
      } catch (error) {
        console.error('Error fetching translation diff:', error);
      }
    };

    // Toggle page selection for batch sync
    const togglePageSelection = (pageId) => {
      const index = selectedPages.value.indexOf(pageId);
      if (index > -1) {
        selectedPages.value.splice(index, 1);
      } else {
        selectedPages.value.push(pageId);
      }
    };

    // Check if page is selected
    const isPageSelected = (pageId) => {
      return selectedPages.value.includes(pageId);
    };

    // Initialize
    onMounted(() => {
      fetchPages();
    });

    return {
      pages,
      loading,
      sourceLanguage,
      targetLanguage,
      selectedPages,
      diffView,
      showDiffModal,
      fetchPages,
      copyTranslation,
      batchSync,
      showTranslationDiff,
      togglePageSelection,
      isPageSelected
    };
  },
  template: `
    <div class="translation-sync-panel">
      <h1>Multilingual Sync Management</h1>
      
      <!-- Language Selection -->
      <div class="language-selector">
        <label>Source Language:</label>
        <select v-model="sourceLanguage">
          <option value="en">English (en)</option>
          <option value="fr">French (fr)</option>
          <option value="es">Spanish (es)</option>
          <option value="de">German (de)</option>
        </select>
        
        <label>Target Language:</label>
        <select v-model="targetLanguage">
          <option value="en">English (en)</option>
          <option value="fr">French (fr)</option>
          <option value="es">Spanish (es)</option>
          <option value="de">German (de)</option>
        </select>
      </div>

      <!-- Batch Sync Button -->
      <div class="batch-actions">
        <button @click="batchSync" :disabled="selectedPages.length === 0">
          Batch Sync Selected Pages ({{ selectedPages.length }})
        </button>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="loading">Loading...</div>

      <!-- Pages Table -->
      <table v-else class="pages-table">
        <thead>
          <tr>
            <th>Select</th>
            <th>Page ID</th>
            <th>Translations</th>
            <th>Missing Translations</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="page in pages" :key="page.id">
            <td><input type="checkbox" @change="togglePageSelection(page.id)" :checked="isPageSelected(page.id)" /></td>
            <td>{{ page.id }}</td>
            <td>
              <span v-for="translation in page.translations" :key="translation.language" class="lang-tag">{{ translation.language }}</span>
            </td>
            <td>
              <span v-for="lang in page.missing_translations" :key="lang" class="missing-lang-tag">{{ lang }}</span>
            </td>
            <td>
              <button @click="copyTranslation(page.id)">Copy Translation</button>
              <button @click="showTranslationDiff(page.id)">Show Diff</button>
            </td>
          </tr>
        </tbody>
      </table>

      <!-- Diff Modal -->
      <div v-if="showDiffModal" class="modal">
        <div class="modal-content">
          <h2>Translation Differences</h2>
          <div v-if="diffView">
            <p>Source: {{ diffView.source_language }} | Target: {{ diffView.target_language }}</p>
            <div v-for="(field, key) in diffView.fields" :key="key" class="diff-field">
              <h3>{{ key }}</h3>
              <div class="diff-values">
                <div class="source-value"><strong>Source:</strong> {{ field.source }}</div>
                <div class="target-value"><strong>Target:</strong> {{ field.target }}</div>
                <div v-if="field.different" class="different">Different</div>
              </div>
            </div>
          </div>
          <button @click="showDiffModal = false">Close</button>
        </div>
      </div>
    </div>
  `
});

// Mount the app
app.mount('#translation-sync-app');
