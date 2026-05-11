/**
 * @typedef {import('../../frontend/node_modules/botasaurus-controls/dist/index').Controls} Controls
 */

/**
 * @param {Controls} controls
 */
function getInput(controls) {
    controls
        .text('keyword', { label: 'Keyword', placeholder: 'e.g. car rental, dentist, gym', isRequired: true })
        .text('location', { label: 'Location', placeholder: 'e.g. New York, London, Manila', isRequired: true })
        .number('max_leads', { label: 'Max Leads', placeholder: 'e.g. 20, 50, 100', defaultValue: 20 })
}
