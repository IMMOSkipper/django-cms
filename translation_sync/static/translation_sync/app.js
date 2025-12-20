const { createApp, ref, computed, onMounted } = Vue;

const app = createApp({
  setup() {
    const pages = ref([]);
    const logs = ref([]);
    const loading = ref(false);
    const syncLoading = ref(false);
    const selectedPages = ref([]);
    const sourceLanguage = ref('');
    const targetLanguages = ref([]);
    const availableLanguages = ref(['en', 'fr', 'de', 'es', 'it']);
    const diffModalVisible = ref(false);
    const currentDiff = ref(null);
    const selectedDiffPage = ref(null);

    const fetchPages = async () => {
      loading.value = true;
      try {
        const response = await fetch('/translation-sync/sync/page_status/');
        pages.value = await response.json();
      } catch (error) {
        console.error('Error fetching pages:', error);
      } finally {
        loading.value = false;
      }
    };

    const fetchLogs = async () => {
      try {
        const response = await fetch('/translation-sync/logs/');
        logs.value = await response.json();
      } catch (error) {
        console.error('Error fetching logs:', error);
      }
    };

    const togglePageSelection = (pageId) => {
      const index = selectedPages.value.indexOf(pageId);
      if (index > -1) {
        selectedPages.value.splice(index, 1);
      } else {
        selectedPages.value.push(pageId);
      }
    };

    const selectAllPages = () => {
      if (selectedPages.value.length === pages.value.length) {
        selectedPages.value = [];
      } else {
        selectedPages.value = pages.value.map(p => p.id);
      }
    };

    const syncTranslations = async () => {
      if (selectedPages.value.length === 0 || !sourceLanguage.value || targetLanguages.value.length === 0) {
        alert('Please select pages, source language, and target languages');
        return;
      }

      syncLoading.value = true;
      try {
        const response = await fetch('/translation-sync/sync/sync/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
          },
          body: JSON.stringify({
            page_ids: selectedPages.value,
            source_language: sourceLanguage.value,
            target_languages: targetLanguages.value
          })
        });

        const result = await response.json();
        alert('Sync completed!');
        fetchPages();
        fetchLogs();
      } catch (error) {
        console.error('Error syncing translations:', error);
        alert('Error syncing translations');
      } finally {
        syncLoading.value = false;
      }
    };

    const showDiff = async (page, sourceLang, targetLang) => {
      try {
        const response = await fetch(`/translation-sync/sync/diff/?page_id=${page.id}&source_lang=${sourceLang}&target_lang=${targetLang}`);
        currentDiff.value = await response.json();
        selectedDiffPage.value = page;
        diffModalVisible.value = true;
      } catch (error) {
        console.error('Error fetching diff:', error);
      }
    };

    const copyTranslation = async (pageId, sourceLang, targetLang) => {
      try {
        const response = await fetch('/translation-sync/sync/sync/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
          },
          body: JSON.stringify({
            page_ids: [pageId],
            source_language: sourceLang,
            target_languages: [targetLang]
          })
        });

        alert('Translation copied!');
        fetchPages();
        fetchLogs();
      } catch (error) {
        console.error('Error copying translation:', error);
        alert('Error copying translation');
      }
    };

    onMounted(() => {
      fetchPages();
      fetchLogs();
    });

    return {
      pages,
      logs,
      loading,
      syncLoading,
      selectedPages,
      sourceLanguage,
      targetLanguages,
      availableLanguages,
      diffModalVisible,
      currentDiff,
      selectedDiffPage,
      fetchPages,
      fetchLogs,
      togglePageSelection,
      selectAllPages,
      syncTranslations,
      showDiff,
      copyTranslation
    };
  }
});

app.mount('#translation-sync-app');
