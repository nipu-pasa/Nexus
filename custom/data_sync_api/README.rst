Data Sync Module
================

This module provides a flexible solution for synchronizing data between two Odoo instances.

Installation
------------

1. Clone this repository to your Odoo instance's custom addons directory.
2. Install the module from Odoo's Apps menu.
3. Ensure that both Odoo instances have XML-RPC enabled.

Configuration
-------------

1. Create an API configuration record (`Data Sync -> Configuration -> API Setting`) with details of the target Odoo instance's XML-RPC settings.
2. Define synchronization tasks (`Data Sync -> Data Sync`) specifying source and destination models, field mappings, batch size, and other options.
3. Optionally, define custom domain filters and authentication credentials as needed.

Usage
-----

1. Configure synchronization tasks by specifying the source and destination models, along with the desired field mappings.
2. Run synchronization tasks manually from the interface (`Data Sync -> Data Sync`) or schedule them to run periodically using Odoo's scheduled actions.
3. Monitor synchronization progress and logs from the interface (`Data Sync -> Data Sync`).

License
-------

This module is licensed under the GNU Affero General Public License v3.0. See the LICENSE file for more details.

Contributing
------------

1. Fork the repository.
2. Create a new branch (`git checkout -b feature/your-feature-name`).
3. Commit your changes (`git commit -am 'Add some feature'`).
4. Push to the branch (`git push origin feature/your-feature-name`).
5. Create a new Pull Request.

Support
-------

If you encounter any issues or have questions, please contact the maintainers or open an issue on GitHub.

Authors
-------

- Bipin Shrestha (https://github.com/Bipin-Stha)

Acknowledgements
----------------

We acknowledge the contributions of the Odoo community and developers.

