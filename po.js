const { generate } = require('youtube-po-token-generator');

generate()
  .then(({ visitorData, poToken }) => {
    // Print the visitorData and poToken separated by a space
    console.log(`${visitorData} ${poToken}`);
  })
  .catch(console.error);
